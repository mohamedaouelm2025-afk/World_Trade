let cachedTradeData = null;

/**
 * Fetches and caches the World Trade Currents dataset from /data/trade.json.
 */
export async function getTradeData() {
  if (cachedTradeData) return cachedTradeData;
  const response = await fetch("/data/trade.json");
  if (!response.ok) {
    throw new Error(`Failed to load trade data: ${response.status}`);
  }
  cachedTradeData = await response.json();
  return cachedTradeData;
}

/**
 * Returns trade indicators and flows for a given ISO-3 country code (e.g., "USA").
 */
export async function getCountryTradeSummary(iso3Code) {
  if (!iso3Code) return null;
  const data = await getTradeData();
  const code = iso3Code.toUpperCase();
  const indicators = data.ind?.[code] || null;
  const flows = (data.flows || []).filter(
    (f) => f.from === code || f.to === code || f.o === code || f.d === code
  );
  return {
    years: data.years || [],
    prelimYear: data.prelim || null,
    indicators,
    flows,
  };
}
