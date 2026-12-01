#!/usr/bin/env bash
# Download the traces used by Sublet into /mnt/data/datasets.
# Re-runnable: curl -C - resumes partial files; finished files are skipped.
set -u
ROOT=/mnt/data/datasets
OSS=https://tre-clusterdata.oss-cn-hangzhou.aliyuncs.com

get() {  # get <url> <dest>
  local url=$1 dest=$2
  mkdir -p "$(dirname "$dest")"
  if [ -f "$dest.done" ]; then echo "[skip] $dest"; return; fi
  echo "[get ] $url"
  for i in 1 2 3 4 5; do
    curl -fL --retry 5 --retry-delay 10 -C - -o "$dest" "$url" && { touch "$dest.done"; echo "[ok  ] $dest"; return; }
    echo "[retry $i] $url"; sleep 15
  done
  echo "[FAIL] $url"
}

github_group() {
# --- small ones first ---
for f in conversation_trace.jsonl synthetic_trace.jsonl toolagent_trace.jsonl; do
  get https://raw.githubusercontent.com/kvcache-ai/Mooncake/main/FAST25-release/traces/$f $ROOT/mooncake/$f
done
for f in job_info_df.csv node_info_df.csv README.md; do
  get https://raw.githubusercontent.com/alibaba/clusterdata/master/cluster-trace-v2026-spot-gpu/$f $ROOT/alibaba-spot-gpu-v2026/$f
done
for f in BurstGPT_1.csv BurstGPT_2.csv BurstGPT_3.csv; do
  get https://github.com/HPMLL/BurstGPT/releases/download/v2.0/$f $ROOT/burstgpt/$f
done
for f in AzureLLMInferenceTrace_code.csv AzureLLMInferenceTrace_conv.csv; do
  get https://raw.githubusercontent.com/Azure/AzurePublicDataset/master/data/$f $ROOT/azure-llm-2023/$f
done

}

oss_group() {
# --- Alibaba maas (ATC'26) ---
for f in app_metrics.csv.zip instance_week_5min.zip instance_daily.zip; do
  get $OSS/cluster-trace-v2026-maas/data/$f $ROOT/alibaba-maas-v2026/zip/$f
done

}

hf_group() {
# --- WildChat-4.8M (86 parquet shards, ~15 GB) ---
for i in $(seq -f "%05g" 0 85); do
  get https://huggingface.co/datasets/allenai/WildChat-4.8M/resolve/main/data/train-$i-of-00086.parquet $ROOT/wildchat-4.8m/train-$i-of-00086.parquet
done

}

azure_group() {
# --- Azure LLM 2024 (GitHub release; slow from here) ---
# GitHub throttles each connection to ~0.3 MB/s, so fetch in parallel ranges
R=https://github.com/Azure/AzurePublicDataset/releases/download/dataset-llm-2024
mkdir -p $ROOT/azure-llm-2024
"$(dirname "$0")/chunked_get.sh" $R/AzureLLMInferenceTrace_code_1week.csv 691989454 $ROOT/azure-llm-2024/AzureLLMInferenceTrace_code_1week.csv 12
"$(dirname "$0")/chunked_get.sh" $R/AzureLLMInferenceTrace_conv_1week.csv 1135195393 $ROOT/azure-llm-2024/AzureLLMInferenceTrace_conv_1week.csv 16

}

# The four groups download in parallel so a slow host does not block the others.
github_group > $ROOT/log.github 2>&1 &
oss_group > $ROOT/log.oss 2>&1 &
hf_group > $ROOT/log.hf 2>&1 &
azure_group > $ROOT/log.azure 2>&1 &
wait
grep -h '^\[' $ROOT/log.* 

# --- unzip Alibaba archives ---
for z in $ROOT/alibaba-maas-v2026/zip/*.zip; do
  [ -f "$z.done" ] || continue
  out=$(dirname "$(dirname "$z")")/data
  [ -f "$z.unzipped" ] || { echo "[unzip] $z"; unzip -q -n "$z" -d "$out" && touch "$z.unzipped"; }
done
echo "ALL DONE"; du -sh $ROOT/*
