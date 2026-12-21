#!/bin/bash
STREAM=$1
START=$2
END=$3
WHERE=${4:-translation-revised.txt}

STREAM=$(printf "%02d" "$STREAM")

for m in $(seq "$START" "$END"); do
	m=$(printf "%03d" "$m");
	msg="S${STREAM}M${m}";
	grep -q "${msg}" "${WHERE}"

	if grep -q -- "$msg" "${WHERE}" 2>/dev/null; then
		echo "${msg} already revised";
	else
		echo "${msg}" >> "${WHERE}"
	fi;
done;
