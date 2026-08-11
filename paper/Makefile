.PHONY: all clean cleanall sync sync-dry

target = main.pdf

srcs = $(wildcard *.tex)

source_dir = $(HOME)/timoneer/paper/
target_dir = $(HOME)/timoneer-paper/
rsync_flags = -avPh \
	--include="*.tex" \
	--include="*.bib" \
	--exclude="*"

all: $(target)

$(target): $(srcs)
	pdflatex $(srcs)
	bibtex main
	pdflatex $(srcs)
	pdflatex $(srcs)

sync-dry:
	rsync --dry-run $(rsync_flags) $(source_dir) $(target_dir)

sync:
	rsync $(rsync_flags) $(source_dir) $(target_dir)

clean:
	latexmk -c

cleanall: clean
	rm -f $(target)
