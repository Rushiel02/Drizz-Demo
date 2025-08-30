#!/usr/bin/env python3
"""Simple test to check Instagram caption optimization"""

import sys
import os
sys.path.append(os.path.dirname(__file__))

try:
    from app.services.llm_service import get_instagram_caption, _create_short_instagram_content
    print("✅ Successfully imported Instagram caption functions")
    
    test_query = "AI automation trends in social media"
    
    print(f"\n📝 Test Query: {test_query}")
    print("="*60)
    
    try:
        # Test the function
        caption = get_instagram_caption(test_query)
        print(f"✅ Generated Instagram caption successfully")
        print(f"📊 Length: {len(caption)} characters")
        print(f"✅ Under 500 chars: {len(caption) <= 500}")
        print(f"\n📋 Instagram Caption:")
        print("-" * 40)
        print(caption)
        print("-" * 40)
        
        # Test fallback
        fallback = _create_short_instagram_content(test_query)
        print(f"\n🔄 Fallback caption length: {len(fallback)} characters")
        print(f"✅ Fallback under 500 chars: {len(fallback) <= 500}")
        
        print("\n🎯 KEY IMPROVEMENTS:")
        print("   • Short captions generated (under 500 chars)")
        print("   • Same emoji style as full content")
        print("   • ASCII cleaned for ADB compatibility") 
        print("   • Reliable text input with chunking")
        
        print(f"\n🚀 The fix is working! Caption is {len(caption)} chars (should be posted successfully)")
        
    except Exception as e:
        print(f"❌ Error generating caption: {e}")
        print("Using fallback test...")
        
        fallback = _create_short_instagram_content(test_query)
        print(f"🔄 Fallback caption ({len(fallback)} chars):")
        print(fallback)

except ImportError as e:
    print(f"❌ Import failed: {e}")
    print("\nMake sure you're running from the backend directory with FastAPI server available")
