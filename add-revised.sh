#!/bin/bash
STREAM=$1
START=$2
END=$3

STREAM=$(printf "%02d" "$STREAM")

for m in $(seq "$START" "$END"); do
	m=$(printf "%03d" "$m");
	msg="S${STREAM}M${m}";
	grep -q "${msg}" translation-revised.txt

	if grep -q -- "$msg" translation-revised.txt 2>/dev/null; then
		echo "${msg} already revised";
	else
		echo "${msg}" # >> translation-revised.txt
	fi;
done;
