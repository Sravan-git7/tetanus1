def generate_report(results: list, summary_stats: dict, output_file: str = "evaluation_report.md"):
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("# Commerce Intelligence Network - Evaluation Report\n\n")
        f.write("## Summary Statistics\n")
        f.write(f"- Total Missions Tested: {summary_stats['total']}\n")
        f.write(f"- Average Response Time: {summary_stats['avg_time']:.2f}s\n")
        f.write(f"- Average Readiness Score: {summary_stats['avg_readiness']:.2f}%\n")
        f.write(f"- Average Confidence Score: {summary_stats['avg_confidence']:.2f}%\n")
        f.write(f"- Missions Returning Zero Recommendations: {summary_stats['zero_recs']}\n")
        f.write(f"- Missions Successfully Completed: {summary_stats['success']}\n\n")
        
        f.write("## Mission Details\n\n")
        for res in results:
            f.write(f"### Mission: {res['mission']}\n")
            
            flags = []
            if res['num_recommendations'] == 0:
                flags.append("⚠ No recommendations found")
            if res['readiness_score'] < 30:
                flags.append("⚠ Low readiness")
            if res['confidence_score'] < 50:
                flags.append("⚠ Low confidence")
                
            if flags:
                f.write(f"**Quality Flags:** {', '.join(flags)}\n\n")
            
            f.write(f"- **Detected Categories:** {', '.join(res['categories'])}\n")
            f.write(f"- **Detected Keywords:** {', '.join(res['keywords'])}\n")
            f.write(f"- **Number of Recommendations:** {res['num_recommendations']}\n")
            f.write(f"- **Bundle Name:** {res['bundle_name']}\n")
            f.write(f"- **Bundle Readiness:** {res['readiness_score']}%\n")
            f.write(f"- **Estimated Cost:** {res['estimated_cost']}\n")
            f.write(f"- **Confidence Score:** {res['confidence_score']}\n")
            f.write(f"- **Inventory Health:** {res['inventory_health']}\n")
            f.write(f"- **Execution Time:** {res['execution_time']:.2f}s\n\n")
            
            f.write("**Top 5 Products:**\n")
            for prod in res['top_5']:
                f.write(f"  - {prod}\n")
            
            f.write(f"\n**Summary:**\n{res['summary']}\n\n")
            f.write("**Shopping Tips:**\n")
            for tip in res['shopping_tips']:
                f.write(f"  - {tip}\n")
            f.write("\n---\n\n")
