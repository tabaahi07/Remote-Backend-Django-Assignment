from rest_framework.views import APIView
from rest_framework.response import Response
from .utils import get_route, optimize_fuel

class FuelRouteView(APIView):
    def get(self, request):
        start = request.query_params.get('start')
        finish = request.query_params.get('finish')
        
        if not start or not finish:
            return Response({"error": "Missing start or finish coordinates (lon,lat)"}, status=400)

        route_data = get_route(start, finish)
        if not route_data:
            return Response({"error": "Route could not be calculated"}, status=400)

        stops, total_cost = optimize_fuel(route_data)

        return Response({
            "total_distance_miles": round(route_data['distance'] * 0.000621371, 2),
            "total_fuel_cost_usd": total_cost,
            "fuel_stops": stops,
            "route_polyline": route_data['geometry']
        })