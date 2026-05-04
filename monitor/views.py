from django.shortcuts import render

# Create your views here.
import csv, json
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.db.models import Avg, Max, Min
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from .models import PowerReading, CameraSnapshot
from .serializers import PowerReadingSerializer, CameraSnapshotSerializer


@method_decorator(csrf_exempt, name='dispatch')
class ReadingIngestView(APIView):
    def post(self, request):
        data = {**request.data, 'has_error': request.data.get('error', False)}
        serializer = PowerReadingSerializer(data=data)
        if serializer.is_valid():
            reading = serializer.save()
            channel_layer = get_channel_layer()
            async_to_sync(channel_layer.group_send)('power_live', {
                'type': 'power_update',
                'data': PowerReadingSerializer(reading).data,
            })
            return Response({'status': 'ok'}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@csrf_exempt
def snapshot_ingest(request):
    if request.method != 'POST':
        return HttpResponse(status=405)
    from django.core.files.base import ContentFile
    snap = CameraSnapshot()
    snap.image.save('snap.jpg', ContentFile(request.body), save=True)
    # Push latest snapshot info to WebSocket clients
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)('power_live', {
        'type': 'power_update',
        'data': {'new_snapshot': True, 'snapshot_id': snap.id},
    })
    return JsonResponse({'status': 'ok', 'id': snap.id})


class ReadingListView(APIView):
    def get(self, request):
        limit    = int(request.query_params.get('limit', 100))
        readings = PowerReading.objects.all()[:limit]
        return Response(PowerReadingSerializer(readings, many=True).data)


class ReadingStatsView(APIView):
    def get(self, request):
        limit = int(request.query_params.get('limit', 500))
        qs    = PowerReading.objects.filter(has_error=False)[:limit]
        stats = qs.aggregate(
            avg_voltage=Avg('voltage'), max_voltage=Max('voltage'), min_voltage=Min('voltage'),
            avg_current=Avg('current'), max_current=Max('current'),
            avg_power=Avg('power'),     max_power=Max('power'),
            avg_pf=Avg('pf'),           min_pf=Min('pf'),
            total_cuts=Max('cut_count'),
        )
        return Response(stats)


class SnapshotListView(APIView):
    def get(self, request):
        limit = int(request.query_params.get('limit', 20))
        snaps = CameraSnapshot.objects.all()[:limit]
        return Response(CameraSnapshotSerializer(
            snaps, many=True, context={'request': request}).data)


def download_csv(request):
    limit    = int(request.GET.get('limit', 1000))
    readings = PowerReading.objects.filter(has_error=False)[:limit]
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="power_readings.csv"'
    writer = csv.writer(response)
    writer.writerow(['Timestamp','Voltage(V)','Current(A)','Power(W)',
                     'Energy(kWh)','Frequency(Hz)','Power Factor',
                     'Cut Count','Relay On'])
    for r in readings:
        writer.writerow([r.timestamp, r.voltage, r.current, r.power,
                         r.energy, r.frequency, r.pf, r.cut_count, r.relay_on])
    return response


def download_json(request):
    limit    = int(request.GET.get('limit', 1000))
    readings = PowerReading.objects.filter(has_error=False)[:limit]
    data     = PowerReadingSerializer(readings, many=True).data
    response = HttpResponse(
        json.dumps(list(data), default=str),
        content_type='application/json'
    )
    response['Content-Disposition'] = 'attachment; filename="power_readings.json"'
    return response


def dashboard(request):
    latest    = PowerReading.objects.filter(has_error=False).first()
    snapshots = CameraSnapshot.objects.all()[:6]
    total     = PowerReading.objects.count()
    errors    = PowerReading.objects.filter(has_error=True).count()
    return render(request, 'monitor/dashboard.html', {
        'latest':    latest,
        'snapshots': snapshots,
        'total':     total,
        'errors':    errors,
    })