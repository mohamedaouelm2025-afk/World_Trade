#!/usr/bin/env bash
# Download the raw inputs into raw/ (git-ignored). Sources are pinned to commits
# so a rebuild reproduces data/data.json exactly.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$ROOT/raw/wdi" "$ROOT/raw/baci" "$ROOT/raw/npm"

# World Bank WDI, Open Numbers mirror (snapshot created 2026-10-18)
WDI="https://raw.githubusercontent.com/open-numbers/ddf--open_numbers--world_development_indicators/1bd7fac42b3d5012353607bf2464a485557fd049/datapoints"
for ind in ny_gdp_mktp_cd ne_exp_gnfs_cd ne_imp_gnfs_cd ne_trd_gnfs_zs bx_gsr_mrch_cd bm_gsr_mrch_cd \
  bx_gsr_nfsv_cd bm_gsr_nfsv_cd tx_val_mrch_cd_wt tm_val_mrch_cd_wt \
  tx_val_food_zs_un tx_val_agri_zs_un tx_val_fuel_zs_un tx_val_mmtl_zs_un tx_val_manf_zs_un \
  tm_val_food_zs_un tm_val_agri_zs_un tm_val_fuel_zs_un tm_val_mmtl_zs_un tm_val_manf_zs_un \
  tx_val_tech_mf_zs tx_val_tech_cd bx_gsr_tran_zs bx_gsr_trvl_zs bx_gsr_insf_zs bx_gsr_cmcp_zs \
  bm_gsr_tran_zs bm_gsr_trvl_zs bm_gsr_insf_zs bm_gsr_cmcp_zs bn_cab_xoka_gd_zs ny_gdp_mktp_kd_zg sp_pop_totl; do
  curl -fsSL -o "$ROOT/raw/wdi/$ind.csv" "$WDI/ddf--datapoints--$ind--by--geo--time.csv"
done
for ind in ny_gdp_mktp_cd ne_exp_gnfs_cd tx_val_mrch_cd_wt bx_gsr_nfsv_cd; do
  curl -fsSL -o "$ROOT/raw/wdi/global_$ind.csv" "$WDI/ddf--datapoints--$ind--by--global--time.csv"
done

# CEPII BACI partner totals for Vietnam and Bangladesh (Trade Data Explorer snapshot, Oct 2026)
curl -fsSL -o "$ROOT/raw/baci/merchandise_partner_annual_2000_2024.csv.gz" \
  "https://raw.githubusercontent.com/Astra-lele/trade-data-explorer/e8bcdbd884aaab54b51523c3359d69858e24d996/downloads/merchandise_partner_annual_2000_2024.csv.gz"

# Natural Earth country shapes
curl -fsSL -o "$ROOT/raw/npm/world-atlas.tgz" "https://registry.npmjs.org/world-atlas/-/world-atlas-2.0.2.tgz"
mkdir -p "$ROOT/raw/npm/world-atlas" && tar xzf "$ROOT/raw/npm/world-atlas.tgz" -C "$ROOT/raw/npm/world-atlas"
echo "raw inputs ready in $ROOT/raw"
