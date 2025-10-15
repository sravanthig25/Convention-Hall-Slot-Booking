#!/usr/bin/env python3
"""
Test script to verify that hall images are accessible
"""

import requests
import time

# Hall images from the updated Dashboard.jsx
HALL_IMAGES = [
    "https://images.unsplash.com/photo-1519167758481-687dd57d44a4?ixlib=rb-4.0.3&auto=format&fit=crop&w=1170&q=80",
    "https://images.unsplash.com/photo-1560439514-40e5e837f554?ixlib=rb-4.0.3&auto=format&fit=crop&w=1170&q=80",
    "https://images.unsplash.com/photo-1497366216548-37526070297c?ixlib=rb-4.0.3&auto=format&fit=crop&w=1170&q=80",
    "https://images.unsplash.com/photo-1517457373958-b7f452f1933e?ixlib=rb-4.0.3&auto=format&fit=crop&w=1170&q=80",
    "https://images.unsplash.com/photo-1566073771259-6a8506099945?ixlib=rb-4.0.3&auto=format&fit=crop&w=1170&q=80",
    "https://images.unsplash.com/photo-1511795409834-ef04bbd61622?ixlib=rb-4.0.3&auto=format&fit=crop&w=1170&q=80",
    "https://images.unsplash.com/photo-1569008532325-5a3b5e3b6a0b?ixlib=rb-4.0.3&auto=format&fit=crop&w=1170&q=80",
    "https://images.unsplash.com/photo-1540555700478-4be289fbecef?ixlib=rb-4.0.3&auto=format&fit=crop&w=1170&q=80"
]

def test_image_url(url, index):
    """Test if an image URL is accessible"""
    try:
        print(f"Testing image {index + 1}...")
        response = requests.head(url, timeout=10)
        
        if response.status_code == 200:
            content_type = response.headers.get('content-type', '')
            if 'image' in content_type:
                print(f"✅ Image {index + 1}: OK ({content_type})")
                return True
            else:
                print(f"❌ Image {index + 1}: Not an image ({content_type})")
                return False
        else:
            print(f"❌ Image {index + 1}: HTTP {response.status_code}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Image {index + 1}: Error - {e}")
        return False

def main():
    """Test all hall images"""
    print("🖼️ Testing Hall Images")
    print("=" * 50)
    
    successful = 0
    total = len(HALL_IMAGES)
    
    for i, url in enumerate(HALL_IMAGES):
        if test_image_url(url, i):
            successful += 1
        time.sleep(0.5)  # Be nice to the server
    
    print("\n" + "=" * 50)
    print(f"📊 Results: {successful}/{total} images accessible")
    
    if successful == total:
        print("🎉 All images are working correctly!")
    else:
        print("⚠️ Some images may not be accessible")
    
    print("\n💡 If images are not showing in the frontend:")
    print("1. Check your internet connection")
    print("2. Verify the URLs in Dashboard.jsx")
    print("3. Check browser console for CORS errors")
    print("4. Try opening the URLs directly in a browser")

if __name__ == "__main__":
    main()

