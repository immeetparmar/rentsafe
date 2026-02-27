import json # trigger reload
import os
from datetime import date
from django.shortcuts import render, redirect
from django.conf import settings
from django.http import HttpResponseBadRequest

def get_json_path():
    return os.path.join(settings.BASE_DIR, 'data', 'listings.json')

def load_data():
    file_path = get_json_path()
    if not os.path.exists(file_path):
        return []
    with open(file_path, 'r') as file:
        try:
            return json.load(file)
        except json.JSONDecodeError:
            return []

def save_data(data):
    file_path = get_json_path()
    with open(file_path, 'w') as file:
        json.dump(data, file, indent=4)

def home(request):
    reviews = load_data()
    
    # Check for filters
    search_query = request.GET.get('search', '').lower()
    red_flag_only = request.GET.get('red_flag') == '1'
    
    # Filter reviews
    filtered_reviews = []
    total_rent = 0
    rent_count = 0
    
    for r in reviews:
        if 'rent' in r and str(r['rent']).isdigit():
            total_rent += float(r['rent'])
            rent_count += 1
            
        # Search filter (Address or Landlord)
        if search_query:
            if search_query not in r.get('landlord', '').lower() and search_query not in r.get('address', '').lower():
                continue
                
        # Ensure overall_rating is always a float for Django templates to avoid ValueError
        if 'overall_rating' in r:
            r['overall_rating'] = float(r['overall_rating'])
        elif 'rating' in r:
            r['overall_rating'] = float(r['rating'])
        else:
            r['overall_rating'] = 5.0

        # Red Flag Filter (Overall Rating 1 or 2)
        if red_flag_only:
            if r['overall_rating'] <= 2.0:
                continue
                
        filtered_reviews.append(r)
        
    avg_rent = round(total_rent / rent_count, 2) if rent_count > 0 else 0
    
    context = {
        'reviews': filtered_reviews,
        'avg_rent': avg_rent,
        'search_query': search_query,
        'red_flag_only': red_flag_only,
    }
    return render(request, 'housing_app/home.html', context)

def create_warning(request):
    if request.method == 'POST':
        landlord = request.POST.get('landlord')
        address = request.POST.get('address')
        rent = request.POST.get('rent')
        warning = request.POST.get('warning')
        
        # CATEGORY RATINGS (Defaults to 3 if missing or empty)
        def get_rating(field, default=3):
            val = request.POST.get(field)
            return int(val) if val and val.strip() else default
            
        cleanliness = get_rating('cleanliness')
        responsiveness = get_rating('responsiveness')
        value = get_rating('value')
        neighborhood = get_rating('neighborhood')
        
        # Calculate overall exact average
        overall_rating = round((cleanliness + responsiveness + value + neighborhood) / 4.0, 1)
        
        reviews = load_data()
        
        # Generate new ID
        new_id = max([r.get('id', 0) for r in reviews], default=0) + 1
        
        new_review = {
            "id": new_id,
            "landlord": landlord,
            "address": address,
            "rent": rent,
            "categories": {
                "cleanliness": cleanliness,
                "responsiveness": responsiveness,
                "value": value,
                "neighborhood": neighborhood
            },
            "overall_rating": overall_rating,
            "warning": warning,
            "date": str(date.today())
        }
        
        reviews.append(new_review)
        save_data(reviews)
        
        return redirect('home')
    return HttpResponseBadRequest("Invalid request")

def delete_warning(request, warning_id):
    if request.method == 'POST':
        reviews = load_data()
        reviews = [r for r in reviews if str(r.get('id', '')) != str(warning_id)]
        save_data(reviews)
        return redirect('home')
    return HttpResponseBadRequest("Invalid request")

def about(request):
    return render(request, 'housing_app/about.html')

def resources(request):
    return render(request, 'housing_app/resources.html')
