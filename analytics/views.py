from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from database import get_collection

@api_view(['GET'])
def get_analytics(request):
    """
    Return comprehensive platform analytics:
    - Total complaints count
    - Breakdown by status (Pending Validation, Verified, Resolved, Rejected)
    - Category distribution
    - Average Urgency Score
    """
    complaints_col = get_collection('complaints')
    all_complaints = complaints_col.find()

    total = complaints_col.count_documents({})

    status_counts = {
        'Pending Validation': 0,
        'Verified': 0,
        'Resolved': 0,
        'Rejected': 0
    }

    category_counts = {}
    urgency_sum = 0

    for c in all_complaints:
        st = c.get('status', 'Pending Validation')
        status_counts[st] = status_counts.get(st, 0) + 1

        cat = c.get('category', 'General Grievance')
        category_counts[cat] = category_counts.get(cat, 0) + 1

        urgency_sum += c.get('urgency_score', 5)

    avg_urgency = round(urgency_sum / total, 1) if total > 0 else 0.0

    return Response({
        'total_complaints': total,
        'status_counts': status_counts,
        'category_counts': category_counts,
        'average_urgency_score': avg_urgency,
        'resolution_rate_percent': round((status_counts['Resolved'] / total * 100), 1) if total > 0 else 0.0
    }, status=status.HTTP_200_OK)
