import json
from channels.generic.websocket import AsyncWebsocketConsumer

class PowerConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.channel_layer.group_add('power_live', self.channel_name)
        await self.accept()

    async def disconnect(self, code):
        await self.channel_layer.group_discard('power_live', self.channel_name)

    async def power_update(self, event):
        await self.send(text_data=json.dumps(event['data']))