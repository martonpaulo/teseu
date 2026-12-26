package main

import (
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func write(t *testing.T, path, text string) {
	t.Helper()
	if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(path, []byte(text), 0o644); err != nil {
		t.Fatal(err)
	}
}

// Rule 18: the check has a test with a planted break, and judging zero files is an error.
func TestThreeOutcomes(t *testing.T) {
	root := t.TempDir()
	allowed := filepath.Join(root, "allowed.txt")
	write(t, allowed, "# comment\ntime\n")
	core := filepath.Join(root, "core")
	write(t, filepath.Join(core, "a.go"), "package core\nimport (\n\t\"time\"\n\t\"example.com/x/core/inner\"\n)\nvar _ = time.Now\nvar _ = inner.X\n")

	var out strings.Builder
	cwd, _ := os.Getwd()
	t.Cleanup(func() { _ = os.Chdir(cwd) })
	_ = os.Chdir(root)
	if code := run("core", allowed, "example.com/x", &out); code != 0 {
		t.Fatalf("clean core: exit %d\n%s", code, out.String())
	}

	write(t, filepath.Join(core, "planted.go"), "package core\nimport _ \"net/http\"\n")
	out.Reset()
	if code := run("core", allowed, "example.com/x", &out); code != 1 || !strings.Contains(out.String(), `"net/http"`) {
		t.Fatalf("planted network import: exit %d\n%s", code, out.String())
	}

	write(t, filepath.Join(root, "empty", "README"), "no Go here")
	out.Reset()
	if code := run("empty", allowed, "example.com/x", &out); code != 2 || !strings.Contains(out.String(), "judged 0 files") {
		t.Fatalf("zero files: exit %d\n%s", code, out.String())
	}
}
