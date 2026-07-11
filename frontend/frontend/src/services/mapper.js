export const mapMission = (missionString) => {
  if (!missionString) return {};
  return {
    category: "AI Recommended",
    occasion: "Custom Mission",
    budget: "Flexible",
    interest: missionString,
    volume: "Live Data"
  };
};

export const mapIntent = (extractedIntent, mission) => {
  if (!extractedIntent) return mapMission(mission);
  
  const budgetObj = extractedIntent.budget || {};
  let budgetStr = "Flexible";
  if (budgetObj.maximum !== null && budgetObj.maximum !== undefined) {
    budgetStr = `Under ₹${budgetObj.maximum.toLocaleString()}`;
  } else if (budgetObj.amount !== null && budgetObj.amount !== undefined) {
    budgetStr = `₹${budgetObj.amount.toLocaleString()}`;
  }
  
  // Safely extract urgency
  let urgencyStr = "Normal";
  if (extractedIntent.constraints?.urgency) {
    if (typeof extractedIntent.constraints.urgency === 'object') {
      urgencyStr = extractedIntent.constraints.urgency.value || String(extractedIntent.constraints.urgency);
    } else {
      urgencyStr = String(extractedIntent.constraints.urgency);
    }
  }

  // Safely extract categories
  let categoriesStr = "Various";
  if (Array.isArray(extractedIntent.categories)) {
    categoriesStr = extractedIntent.categories.map(c => typeof c === 'object' ? JSON.stringify(c) : String(c)).join(", ");
  } else if (extractedIntent.categories) {
    categoriesStr = String(extractedIntent.categories);
  }
  
  return {
    mission: String(extractedIntent.primary_mission || mission || "Custom Search"),
    categories: categoriesStr,
    budget: String(budgetStr),
    urgency: String(urgencyStr),
    confidence: extractedIntent.overall_confidence !== undefined && extractedIntent.overall_confidence !== null
      ? `${Math.round(Number(extractedIntent.overall_confidence) * 100)}%`
      : "High"
  };
};

export const mapRecommendations = (products) => {
  if (!Array.isArray(products)) return [];
  
  const gradients = [
    "from-amber-500/20 to-orange-600/30",
    "from-emerald-500/20 to-teal-600/30",
    "from-indigo-500/20 to-purple-600/30",
    "from-cyan-500/20 to-blue-600/30",
    "from-purple-500/20 to-pink-600/30",
    "from-zinc-500/20 to-neutral-600/30"
  ];

  return products.map((rec, index) => {
    return {
      id: rec.product_id || `gen_product_${index}`,
      name: rec.name || "Unknown Product",
      brand: rec.brand || "",
      category: rec.category || "",
      price: rec.price ? `₹${rec.price.toLocaleString()}` : "Price TBD",
      originalPrice: rec.original_price ? `₹${rec.original_price.toLocaleString()}` : "",
      rating: rec.rating !== undefined && rec.rating !== null ? rec.rating : null,
      reviews: rec.reviews !== undefined && rec.reviews !== null ? rec.reviews : null,
      quality_score: rec.quality_score || 0,
      final_score: rec.final_score || 0,
      imageColor: gradients[index % gradients.length],
      image_url: rec.image_url || "",
      product_url: rec.product_url || "",
      justification: rec.justification || "Recommended by CIN.",
      whyWePickedThis: rec.justification || "Recommended by CIN."
    };
  });
};

export const mapBundle = (bundle) => {
  if (!bundle) return null;
  return {
    bundle_id: bundle.bundle_id || "",
    name: bundle.name || "Unnamed Bundle",
    total_price: bundle.total_price || 0,
    bundle_score: bundle.bundle_score || 0,
    product_count: bundle.product_count || 0,
    readiness_score: bundle.readiness_score || 0,
    completion_percentage: bundle.completion_percentage || 0,
    essential_items_missing: bundle.essential_items_missing || [],
    estimated_remaining_cost: bundle.estimated_remaining_cost || 0,
    remaining_budget: bundle.remaining_budget || 0
  };
};

export const mapAnalytics = (analytics) => {
  if (!analytics) return {};
  
  let strategyStr = "";
  if (Array.isArray(analytics.shopping_strategy)) {
    strategyStr = analytics.shopping_strategy.join(" ");
  } else if (typeof analytics.shopping_strategy === 'string') {
    strategyStr = analytics.shopping_strategy;
  }

  return {
    ...analytics,
    shopping_strategy: strategyStr
  };
};

export const mapSummary = (summary) => {
  return summary || "We have analyzed your request and prepared the following purchasing plan.";
};

export const mapShoppingTips = (tips) => {
  if (!Array.isArray(tips)) return [];
  return tips;
};

export const mapBackendResponseToFrontend = (backendResponse) => {
  if (!backendResponse) {
    return {
      intent: {},
      shoppingPlan: [],
      bundle: null,
      analytics: {},
      summary: "Response unavailable.",
      shoppingTips: [],
      rawIntent: null,
      decisionTimeline: [],
      logistics: { warehouse: null, supplier: null, fulfillment: null },
      missingCategories: [],
      commerceNetwork: null,
      completionScore: 0,
      needs_clarification: false,
      clarification_questions: [],
      pipeline_stats: {},
      status: "error",
      mission: ""
    };
  }

  return {
    intent: mapIntent(backendResponse.extracted_intent, backendResponse.mission),
    shoppingPlan: mapRecommendations(backendResponse.products),
    bundle: backendResponse.bundles && backendResponse.bundles.length > 0 ? mapBundle(backendResponse.bundles[0]) : null,
    analytics: {},
    summary: backendResponse.explanation || "CIN has assembled your cart.",
    shoppingTips: [],
    
    // Phase 3 UI Polish Fields
    rawIntent: backendResponse.extracted_intent,
    decisionTimeline: backendResponse.decision_timeline || [],
    logistics: {
      warehouse: Array.isArray(backendResponse.warehouse_information) && backendResponse.warehouse_information.length > 0
        ? backendResponse.warehouse_information[0]
        : null,
      supplier: Array.isArray(backendResponse.supplier_information) && backendResponse.supplier_information.length > 0
        ? backendResponse.supplier_information[0]
        : null,
      fulfillment: backendResponse.fulfillment_plan || null
    },
    missingCategories: Array.isArray(backendResponse.missing_categories) ? backendResponse.missing_categories.map(String) : [],
    commerceNetwork: backendResponse.commerce_network || null,
    completionScore: backendResponse.completion_score || 0,

    // Dynamic Flow Fields
    needs_clarification: backendResponse.needs_clarification || false,
    clarification_questions: backendResponse.clarification_questions || [],
    pipeline_stats: backendResponse.pipeline_stats || {},
    status: backendResponse.status || "success",
    mission: backendResponse.mission || ""
  };
};
