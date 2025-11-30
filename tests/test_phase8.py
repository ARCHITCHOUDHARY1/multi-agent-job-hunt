"""
Phase 8: LangGraph Supervisor - Test Script

This script demonstrates:
1. Intelligent query routing to appropriate agents
2. Multi-agent orchestration via LangGraph
3. Natural language interface
4. Unified entry point for all functionality

Usage:
    python test_phase8.py
"""
import sys
import logging
from datetime import datetime

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

from src.supervisor import process_query
from src.utils.helpers import get_stats

# Sample queries for testing
TEST_QUERIES = [
    "Find me software engineer jobs in USA",
    "I need to improve my DSA skills, create a learning plan",
    "Help me prepare for an interview at Google",
    "Generate mock interview questions for me",
    "What's a good salary range for 3 years experience?",
    "Optimize my resume for ATS",
    "Create an application for a Python developer role",
    "Show me my stats"
]

def test_supervisor():
    """Test the LangGraph supervisor with various queries."""
    print("\n" + "="*70)
    print("🎛️  PHASE 8: LANGGRAPH SUPERVISOR - TEST")
    print("="*70 + "\n")
    
    # Check prerequisites
    stats = get_stats()
    print(f"📊 System Stats:")
    print(f"   Personal documents: {stats['personal_documents']}")
    print(f"   Jobs in database: {stats['total_jobs']}\n")
    
    print("="*70)
    print("🧪 TESTING INTELLIGENT QUERY ROUTING")
    print("="*70 + "\n")
    
    print(f"Testing {len(TEST_QUERIES)} different query types...\n")
    
    results = []
    
    for i, query in enumerate(TEST_QUERIES, 1):
        print("-" * 70)
        print(f"Test {i}/{len(TEST_QUERIES)}")
        print("-" * 70)
        print(f"Query: \"{query}\"")
        print()
        
        try:
            result = process_query(query)
            
            if result.get("success"):
                route = result.get("route")
                agent_result = result.get("result", {})
                
                print(f"✅ Routed to: {route.upper()} agent")
                print(f"   Message: {agent_result.get('message', 'N/A')}")
                
                # Show agent-specific results
                if route == "matching":
                    print(f"   Matches: {agent_result.get('matches', 0)}")
                    if agent_result.get('top_jobs'):
                        print(f"   Top job: {agent_result['top_jobs'][0]['title']}")
                
                elif route == "improvement":
                    print(f"   Roadmap: {agent_result.get('days', 0)} days")
                    print(f"   Skills: {', '.join(agent_result.get('skills', []))}")
                
                elif route == "interview":
                    print(f"   Company: {agent_result.get('company', 'N/A')}")
                    print(f"   Topics: {agent_result.get('topics', 0)}")
                
                elif route == "mock":
                    print(f"   Questions: {agent_result.get('questions_generated', 0)}")
                
                elif route == "salary":
                    print(f"   Range: {agent_result.get('range', 'N/A')}")
                    print(f"   Target: {agent_result.get('target', 'N/A')}")
                
                elif route == "resume":
                    print(f"   Optimized: {agent_result.get('optimized_length', 0)} chars")
                
                elif route == "application":
                    print(f"   Job: {agent_result.get('job', 'N/A')}")
                    print(f"   Company: {agent_result.get('company', 'N/A')}")
                
                elif route == "general":
                    print(f"   Available agents: {len(agent_result.get('available_agents', []))}")
                
                results.append({
                    "query": query,
                    "route": route,
                    "success": True
                })
                
            else:
                print(f"❌ Error: {result.get('error', 'Unknown error')}")
                results.append({
                    "query": query,
                    "route": None,
                    "success": False
                })
            
            print()
            
        except Exception as e:
            print(f"❌ Exception: {e}")
            print()
            results.append({
                "query": query,
                "route": None,
                "success": False,
                "error": str(e)
            })
    
    # Summary
    print("="*70)
    print("📊 TEST SUMMARY")
    print("="*70 + "\n")
    
    successful = sum(1 for r in results if r["success"])
    print(f"Total Queries: {len(results)}")
    print(f"Successful: {successful}/{len(results)} ({successful/len(results)*100:.0f}%)")
    print()
    
    # Route distribution
    print("Route Distribution:")
    routes = {}
    for r in results:
        if r.get("route"):
            routes[r["route"]] = routes.get(r["route"], 0) + 1
    
    for route, count in sorted(routes.items()):
        print(f"   {route:15s}: {count} queries")
    print()
    
    # Interactive mode
    print("="*70)
    print("🎯 INTERACTIVE MODE")
    print("="*70 + "\n")
    
    print("Enter your queries (or 'quit' to exit):")
    print("Examples:")
    for example in TEST_QUERIES[:3]:
        print(f"   - {example}")
    print()
    
    while True:
        try:
            user_query = input("You: ").strip()
            
            if not user_query:
                continue
            
            if user_query.lower() in ['quit', 'exit', 'q']:
                print("\n👋 Goodbye!\n")
                break
            
            print()
            result = process_query(user_query)
            
            if result.get("success"):
                route = result.get("route")
                agent_result = result.get("result", {})
                
                print(f"🤖 Agent: {route.upper()}")
                print(f"📝 {agent_result.get('message', 'Processed successfully')}")
                print()
            else:
                print(f"❌ Error: {result.get('error')}\n")
                
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!\n")
            break
        except EOFError:
            print("\n\n👋 Goodbye!\n")
            break
        except Exception as e:
            print(f"❌ Error: {e}\n")


def demo_supervisor():
    """Quick demo of supervisor functionality."""
    print("\n" + "="*70)
    print("🎛️  LANGGRAPH SUPERVISOR - QUICK DEMO")
    print("="*70 + "\n")
    
    queries = [
        "Find software engineer jobs",
        "Create a learning plan for me",
        "Show my stats"
    ]
    
    for query in queries:
        print(f"Query: \"{query}\"")
        result = process_query(query)
        
        if result.get("success"):
            print(f"✅ Route: {result.get('route')}")
            print(f"   {result.get('result', {}).get('message', 'Success')}")
        else:
            print(f"❌ Error: {result.get('error')}")
        print()


if __name__ == "__main__":
    if "--help" in sys.argv or "-h" in sys.argv:
        print("\nUsage: python test_phase8.py [--demo]")
        print("\nOptions:")
        print("  --demo    Run quick demo instead of full test")
        print("\nFeatures:")
        print("  - Intelligent query routing")
        print("  - Multi-agent orchestration")
        print("  - Natural language interface")
        print("  - Interactive mode\n")
        sys.exit(0)
    
    if "--demo" in sys.argv:
        demo_supervisor()
    else:
        test_supervisor()
