.PHONY: all clean cleanall

target = main.pdf

srcs = $(wildcard *.tex)

all: $(target)

$(target): $(srcs)
	pdflatex $(srcs)
	bibtex main
	pdflatex $(srcs)
	pdflatex $(srcs)

clean:
	latexmk -c

cleanall: clean
	rm -f $(target)
