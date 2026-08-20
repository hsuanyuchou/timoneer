.PHONY: all clean cleanall sync sync-status sync-diff

target = main.pdf

srcs = $(wildcard *.tex)

source_dir = $(HOME)/timoneer/paper
target_dir = $(HOME)/timoneer-paper
rsync_flags = -avPh \
	--include="*.tex" \
	--include="*.bib" \
	--exclude="*"

sync_files = $(sort $(notdir \
	$(wildcard $(source_dir)/*.tex) $(wildcard $(source_dir)/*.bib) \
	$(wildcard $(target_dir)/*.tex) $(wildcard $(target_dir)/*.bib)))

sync_relabel = sed \
	-e "s|$(patsubst /%,%,$(target_dir))|overleaf|g" \
	-e "s|$(patsubst /%,%,$(source_dir))|paper|g"

all: $(target)

$(target): $(srcs)
	pdflatex main.tex
	bibtex main
	pdflatex main.tex
	pdflatex main.tex

sync:
	rsync $(rsync_flags) $(source_dir)/ $(target_dir)/

sync-status:
	@for f in $(sync_files); do \
		a="$(target_dir)/$$f"; b="$(source_dir)/$$f"; \
		s=M; \
		[ -f "$$a" ] || { a=/dev/null; s=A; }; \
		[ -f "$$b" ] || { b=/dev/null; s=D; }; \
		git diff --no-index --numstat "$$a" "$$b" \
			| awk -v f="$$f" -v s="$$s" \
				'{printf "%s  %-40s +%s -%s\n", s, f, $$1, $$2}'; \
	done; true

sync-diff:
	@for f in $(sync_files); do \
		a="$(target_dir)/$$f"; b="$(source_dir)/$$f"; \
		[ -f "$$a" ] || a=/dev/null; \
		[ -f "$$b" ] || b=/dev/null; \
		git diff --no-index --color --no-prefix "$$a" "$$b" | $(sync_relabel); \
	done; true

clean:
	latexmk -c

cleanall: clean
	rm -f $(target)
