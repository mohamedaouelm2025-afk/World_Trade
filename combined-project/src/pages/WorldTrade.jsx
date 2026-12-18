import React from "react";

const WorldTrade = () => {
  return (
    <div className="w-full flex flex-col" style={{ minHeight: "calc(100vh - 80px)" }}>
      <div className="px-4 py-3 bg-white border-b border-gray-200 flex items-center justify-between">
        <div>
          <h1 className="text-xl font-semibold text-gray-900">World Trade Currents</h1>
          <p className="text-sm text-gray-500">
            Interactive global trade corridors, IMF/World Bank indicators, and historical events
          </p>
        </div>
        <a
          href="/trade/index.html"
          target="_blank"
          rel="noopener noreferrer"
          className="text-sm font-medium text-blue-600 hover:text-blue-800"
        >
          Open fullscreen &rarr;
        </a>
      </div>
      <div className="flex-1 w-full bg-gray-950">
        <iframe
          src="/trade/index.html"
          title="World Trade Currents"
          className="w-full border-0"
          style={{ height: "calc(100vh - 150px)", minHeight: "600px" }}
        />
      </div>
    </div>
  );
};

export default WorldTrade;
