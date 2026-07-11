import { mapBackendResponseToFrontend } from './mapper';

const USE_MOCK_API = false; // Set to false to connect to FastAPI backend
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

// Initialize localStorage values for simulation if not set
if (!localStorage.getItem('cos_dino_searches')) {
  localStorage.setItem('cos_dino_searches', '3');
}
if (!localStorage.getItem('cos_puzzle_stock')) {
  localStorage.setItem('cos_puzzle_stock', '5');
}
if (!localStorage.getItem('cos_search_history')) {
  localStorage.setItem('cos_search_history', JSON.stringify([]));
}

// Helper to delay simulation (polishing skeleton loading states)
const delay = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

export const postIntent = async (queryOrConfig, profile = "balanced", sessionId = null, clarificationAnswers = null) => {
  let query = queryOrConfig;
  let session_id = sessionId;
  let clarification_answers = clarificationAnswers;
  
  if (typeof queryOrConfig === 'object' && queryOrConfig !== null) {
    query = queryOrConfig.query;
    profile = queryOrConfig.profile || profile;
    session_id = queryOrConfig.session_id || queryOrConfig.sessionId || session_id;
    clarification_answers = queryOrConfig.clarification_answers || queryOrConfig.clarificationAnswers || clarification_answers;
  }

  const response = await fetch(`${API_BASE_URL}/api/v1/recommend`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      query: query,
      session_id: session_id || null,
      clarification_answers: clarification_answers || null,
      profile: profile || "balanced"
    }),
  });
  if (!response.ok) {
    let errorDetail = '';
    try {
      const errData = await response.json();
      errorDetail = errData.detail || response.statusText;
    } catch {
      errorDetail = response.statusText;
    }
    throw new Error(`API Error (${response.status}): ${errorDetail}`);
  }
  const rawData = await response.json();
  return mapBackendResponseToFrontend(rawData);
};

export const postSellerQuery = async (query) => {
  if (!USE_MOCK_API) {
    const response = await fetch(`${API_BASE_URL}/api/seller-query`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query }),
    });
    if (!response.ok) throw new Error('Backend error');
    return await response.json();
  }

  await delay(1200); // 1.2s seller query processing time

  const lowerQuery = query.toLowerCase();

  if (lowerQuery.includes('drop') || lowerQuery.includes('sales') || lowerQuery.includes('yesterday')) {
    return {
      answer: "Your aggregate sales dropped by **18%** yesterday. This was driven by a temporary **30% drop in traffic** in the **Electronics** category (primarily affecting Smart Coffee Mugs). However, your **Toys & Games** category remained resilient, with a spike in search volume. Here is your daily revenue trend for the past week:",
      chartType: "area",
      chartData: [
        { day: "Mon", sales: 24200 },
        { day: "Tue", sales: 26800 },
        { day: "Wed", sales: 25100 },
        { day: "Thu", sales: 27900 },
        { day: "Fri", sales: 28400 },
        { day: "Sat (Yesterday)", sales: 21500, isHighlight: true },
        { day: "Sun (Today)", sales: 23800 }
      ],
      chartConfig: {
        dataKey: "sales",
        name: "Sales Volume (₹)"
      }
    };
  } else if (lowerQuery.includes('reorder') || lowerQuery.includes('inventory') || lowerQuery.includes('stock')) {
    const dinoSearches = parseInt(localStorage.getItem('cos_dino_searches') || '3', 10);
    const puzzleStock = parseInt(localStorage.getItem('cos_puzzle_stock') || '5', 10);
    
    return {
      answer: `Inventory analysis shows critical stock levels for items experiencing search spikes. Specifically, **${dinoSearches} shoppers** searched for dinosaur products today, resulting in the **Dinosaur Puzzle Set** dropping to **${puzzleStock} units** (well below safety threshold of 30). I suggest raising a purchase order of **25 units** to replenish. Current versus safety stock comparisons:`,
      chartType: "bar",
      chartData: [
        { name: "Dino Puzzle", stock: puzzleStock, safety: 30, reorder: 25 },
        { name: "Dino LEGO", stock: 8, safety: 20, reorder: 12 },
        { name: "Smart Mug", stock: 45, safety: 25, reorder: 0 }
      ],
      chartConfig: {
        keys: ["stock", "safety"],
        names: ["Current Stock", "Safety Stock"]
      }
    };
  } else {
    return {
      answer: "I am ready to analyze your inventory levels, traffic patterns, and order history. To see charts and advanced insights, you can try asking: \n- *'Why did my sales drop yesterday?'*\n- *'What should I reorder?'*",
      chartType: null,
      chartData: null
    };
  }
};

export const getIntelligenceLoop = async () => {
  if (!USE_MOCK_API) {
    const response = await fetch(`${API_BASE_URL}/api/intelligence-loop`);
    if (!response.ok) throw new Error('Backend error');
    return await response.json();
  }

  // Read live search state
  const dinoSearches = localStorage.getItem('cos_dino_searches') || '3';
  const puzzleStock = localStorage.getItem('cos_puzzle_stock') || '5';

  return {
    searchesCount: dinoSearches,
    stockLeft: puzzleStock,
    productName: "Dinosaur Puzzle Set",
    searchQuery: "dinosaur gifts",
    suggestedReorder: 25
  };
};

export const triggerReorder = async () => {
  // Simulates ordering stock, which resolves the stock alert!
  await delay(1000);
  localStorage.setItem('cos_puzzle_stock', '30'); // Reset stock to safety
  localStorage.setItem('cos_dino_searches', '0'); // Reset searches
  return { success: true };
};

export const resetDemoState = () => {
  localStorage.setItem('cos_dino_searches', '3');
  localStorage.setItem('cos_puzzle_stock', '5');
  localStorage.setItem('cos_search_history', JSON.stringify([]));
  return true;
};
