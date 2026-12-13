#!/usr/bin/env bash
# render_check.sh: render a ManimGX scene (or take an existing MP4), report duration/resolution/fps,
# extract frames at key timestamps, score each frame for blankness, and build one contact sheet.
#
# Usage:
#   render_check.sh scene.py [SceneName] [options]      render, then check
#   render_check.sh --video out.mp4 [options]           check an existing video only
# Options:
#   -r WxH        resolution for the render (default 854x480, a draft)
#   --fps N       frame rate for the render (default 24)
#   -t LIST       comma-separated seconds and/or 'mid', 'end' (default: 0.5,25%,50%,75%,end)
#                 percentages are of the duration
#   --out DIR     where frames go (default: <video dir>/frames_<video name>)
#   --gif         also write <video>.gif (palettegen, 480 px wide, 12 fps)
#   --final       render at 1920x1080 60 fps (overrides -r/--fps)
# Prints one line per frame: path, time, stddev of grey levels (0-255). stddev < 3 means the frame is
# (nearly) one flat colour: a blank or not-yet-drawn frame. Then a contact sheet path to Read in one go.
set -euo pipefail

RES="854x480"; FPS="24"; TIMES="0.5,25%,50%,75%,end"; OUT=""; GIF=0; VIDEO=""; SCENE_FILE=""; SCENE=""
while [ $# -gt 0 ]; do
  case "$1" in
    -r) RES="$2"; shift 2;;
    --fps) FPS="$2"; shift 2;;
    -t) TIMES="$2"; shift 2;;
    --out) OUT="$2"; shift 2;;
    --gif) GIF=1; shift;;
    --final) RES="1920x1080"; FPS="60"; shift;;
    --video) VIDEO="$2"; shift 2;;
    -h|--help) sed -n '2,17p' "$0"; exit 0;;
    *) if [ -z "$SCENE_FILE" ]; then SCENE_FILE="$1"; else SCENE="$1"; fi; shift;;
  esac
done

for tool in ffmpeg ffprobe; do
  command -v "$tool" >/dev/null || { echo "missing $tool (brew install ffmpeg / apt install ffmpeg)" >&2; exit 2; }
done

if [ -z "$VIDEO" ]; then
  [ -n "$SCENE_FILE" ] || { echo "give a scene file or --video" >&2; exit 2; }
  command -v manimgx >/dev/null || { echo "manimgx not on PATH (pip install manimgx, Python 3.13+)" >&2; exit 2; }
  LOG="$(mktemp)"
  set +e
  manimgx render "$SCENE_FILE" ${SCENE:+"$SCENE"} -r "$RES" --fps "$FPS" 2>&1 | tee "$LOG"
  rc=${PIPESTATUS[0]}
  set -e
  [ "$rc" -eq 0 ] || { echo "RENDER FAILED (exit $rc), see the traceback above" >&2; exit "$rc"; }
  # manimgx prints "<Name>.mp4  10.85 s, 854x480 ..." first; the file sits beside the scene file.
  name="$(grep -oE '[A-Za-z0-9_./-]+\.mp4' "$LOG" | head -1)"
  rm -f "$LOG"
  dir="$(cd "$(dirname "$SCENE_FILE")" && pwd)"
  if [ -f "$dir/$(basename "$name")" ]; then VIDEO="$dir/$(basename "$name")"; else VIDEO="$name"; fi
fi
[ -f "$VIDEO" ] || { echo "video not found: $VIDEO" >&2; exit 2; }

W="$(ffprobe -v error -select_streams v:0 -show_entries stream=width -of csv=p=0 "$VIDEO")"
H="$(ffprobe -v error -select_streams v:0 -show_entries stream=height -of csv=p=0 "$VIDEO")"
RATE="$(ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of csv=p=0 "$VIDEO")"
DUR="$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$VIDEO")"
FRAMES="$(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 "$VIDEO")"
echo "VIDEO $VIDEO"
echo "duration=${DUR}s resolution=${W}x${H} fps=${RATE} frames=${FRAMES} size=$(du -h "$VIDEO" | cut -f1)"

base="$(basename "${VIDEO%.*}")"
[ -n "$OUT" ] || OUT="$(dirname "$VIDEO")/frames_${base}"
mkdir -p "$OUT"
rm -f "$OUT"/f_*.png

i=0; list=()
IFS=',' read -ra TS <<<"$TIMES"
for t in "${TS[@]}"; do
  t="$(echo "$t" | tr -d ' ')"
  case "$t" in
    end) sec="$(awk -v d="$DUR" 'BEGIN{s=d-0.06; if(s<0)s=0; printf "%.3f", s}')";;
    mid) sec="$(awk -v d="$DUR" 'BEGIN{printf "%.3f", d/2}')";;
    *%) sec="$(awk -v d="$DUR" -v p="${t%\%}" 'BEGIN{printf "%.3f", d*p/100}')";;
    *) sec="$t";;
  esac
  f="$(printf '%s/f_%02d_t%s.png' "$OUT" "$i" "$sec")"
  if [ "$t" = "end" ]; then
    # seeking near the end can land past the last frame (manimgx MP4s also trip -sseof), so pick the
    # last frame by its index; decoding a short clip in full is cheap
    ffmpeg -v error -y -i "$VIDEO" -vf "select=eq(n\\,$((FRAMES-1)))" -fps_mode passthrough -frames:v 1 -update 1 "$f"
  else
    ffmpeg -v error -y -ss "$sec" -i "$VIDEO" -frames:v 1 "$f"
  fi
  [ -s "$f" ] || { echo "could not extract a frame at t=$sec" >&2; continue; }
  # grey-level standard deviation on a 64x36 thumbnail: cheap "is anything drawn?" score
  sd="$(ffmpeg -v error -i "$f" -vf scale=64:36,format=gray -f rawvideo - | od -An -tu1 -v | \
        awk '{for(k=1;k<=NF;k++){s+=$k; q+=$k*$k; n++}} END{m=s/n; v=q/n-m*m; if(v<0)v=0; printf "%.1f", sqrt(v)}')"
  flag=""; awk -v s="$sd" 'BEGIN{exit !(s<3)}' && flag="  <-- BLANK?"
  echo "frame $f t=${sec}s stddev=${sd}${flag}"
  list+=("$f"); i=$((i+1))
done

# contact sheet: all frames side by side (max 3 per row), each 640 px wide, labelled by order
n=${#list[@]}; cols=$(( n < 3 ? n : 3 )); rows=$(( (n + cols - 1) / cols ))
sheet="$OUT/contact_sheet.png"
inputs=(); for f in "${list[@]}"; do inputs+=(-i "$f"); done
filter=""; for k in $(seq 0 $((n-1))); do filter+="[$k:v]scale=640:-2[s$k];"; done
for k in $(seq 0 $((n-1))); do filter+="[s$k]"; done
if [ "$n" -gt 1 ]; then
  layout=""; for k in $(seq 0 $((n-1))); do c=$((k % cols)); r=$((k / cols)); layout+="${layout:+|}$((c*640))_$((r*640*H/W))"; done
  filter+="xstack=inputs=$n:layout=$layout:fill=gray"
  ffmpeg -v error -y "${inputs[@]}" -filter_complex "$filter" "$sheet"
else
  cp "${list[0]}" "$sheet"
fi
echo "contact sheet (frames left to right, top to bottom): $sheet"

if [ "$GIF" -eq 1 ]; then
  gif="${VIDEO%.*}.gif"
  ffmpeg -v error -y -i "$VIDEO" -vf "fps=12,scale=480:-1:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4" "$gif"
  echo "gif $gif ($(du -h "$gif" | cut -f1))"
fi
