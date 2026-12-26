// Command checkcore refuses any import in the core that is not on the allowed list (rule 2).
// It proves that it can fail (rule 18): it prints how many files it judged, and zero is an error.
//
//	go run ./tool/checkcore -allowed tool/checkcore/allowed.txt -module example.com/lend core
//
// Exit codes: 0 every import is allowed, 1 an import is refused, 2 the check could not judge.
package main

import (
	"bufio"
	"flag"
	"fmt"
	"go/parser"
	"go/token"
	"io"
	"os"
	"path/filepath"
	"strconv"
	"strings"
)

func main() {
	allowed := flag.String("allowed", "tool/checkcore/allowed.txt", "file with one allowed import per line")
	module := flag.String("module", "example.com/lend", "module path; the core's own packages are allowed")
	flag.Parse()
	if flag.NArg() != 1 {
		fmt.Fprintln(os.Stderr, "usage: checkcore [-allowed FILE] [-module PATH] CORE_DIR")
		os.Exit(2)
	}
	os.Exit(run(flag.Arg(0), *allowed, *module, os.Stdout))
}

func readList(path string) (map[string]bool, error) {
	f, err := os.Open(path)
	if err != nil {
		return nil, err
	}
	defer f.Close()
	list := map[string]bool{}
	sc := bufio.NewScanner(f)
	for sc.Scan() {
		line := strings.TrimSpace(sc.Text())
		if line != "" && !strings.HasPrefix(line, "#") {
			list[line] = true
		}
	}
	return list, sc.Err()
}

func run(dir, allowedPath, module string, out io.Writer) int {
	allowed, err := readList(allowedPath)
	if err != nil {
		fmt.Fprintln(out, "checkcore:", err)
		return 2
	}
	own := module + "/" + filepath.ToSlash(filepath.Clean(dir))
	judged, refused := 0, 0
	walkErr := filepath.WalkDir(dir, func(path string, d os.DirEntry, err error) error {
		if err != nil {
			return err
		}
		if d.IsDir() || !strings.HasSuffix(path, ".go") || strings.HasSuffix(path, "_test.go") {
			return nil
		}
		f, err := parser.ParseFile(token.NewFileSet(), path, nil, parser.ImportsOnly)
		if err != nil {
			return err
		}
		judged++
		for _, imp := range f.Imports {
			name, _ := strconv.Unquote(imp.Path.Value)
			if allowed[name] || name == own || strings.HasPrefix(name, own+"/") {
				continue
			}
			refused++
			fmt.Fprintf(out, "%s imports %q, which is not on the allowed list\n", path, name)
		}
		return nil
	})
	if walkErr != nil {
		fmt.Fprintln(out, "checkcore:", walkErr)
		return 2
	}
	fmt.Fprintf(out, "checkcore: judged %d files, refused %d imports\n", judged, refused)
	switch {
	case judged == 0:
		return 2
	case refused > 0:
		return 1
	}
	return 0
}
