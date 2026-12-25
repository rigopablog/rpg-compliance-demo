#!/usr/bin/env bash
# Download the public sanctions lists Watchman expects in INITIAL_DATA_DIRECTORY.
# Run on the host. Screening itself stays on localhost after these files are in place.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DEST="${ROOT}/data/lists"
mkdir -p "${DEST}"

download() {
  local url="$1"
  local out="$2"
  echo "Fetching ${out}"
  curl -fsSL --retry 3 --retry-delay 2 -o "${DEST}/${out}.tmp" "${url}"
  mv "${DEST}/${out}.tmp" "${DEST}/${out}"
}

download "https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/sdn.csv" "sdn.csv"
download "https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/add.csv" "add.csv"
download "https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/alt.csv" "alt.csv"
download "https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/sdn_comments.csv" "sdn_comments.csv"
download "https://webgate.ec.europa.eu/fsd/fsf/public/files/csvFullSanctionsList_1_1/content?token=dG9rZW4tMjAxNw" "eu_csl.csv"
download "https://sanctionslist.fcdo.gov.uk/docs/UK-Sanctions-List.csv" "UK_Sanctions_List.csv"
download "https://scsanctions.un.org/resources/xml/en/consolidated.xml" "un_consolidated.xml"

echo "Lists saved in ${DEST}"
ls -lh "${DEST}"
