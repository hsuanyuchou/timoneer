IDS := 10 11 12 13 14 15 16 17 18 19 1a 1b 1c
TARGETS := $(foreach id,$(IDS),bot$(id).stackplot.png)

.PHONY: all
all: $(TARGETS)

# Pattern rule: How to create the .png from the .tsv
bot%.stackplot.png: feed-bot%.timestamp-uri-feedContext.tsv
	uv run plot-stackplot-from-tsv.py $<
	mv output.png $@

# Clean up generated plots
clean:
	rm -f *.stackplot.png
