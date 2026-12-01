'use strict';

// Open the file for a simulation, or serve it with server.py for authenticated access.
const PPE_EVENTS_ENDPOINT = location.protocol === 'file:' ? '' : '/api/ppe/events';

const PpeBackend = {
 enabled: Boolean(PPE_EVENTS_ENDPOINT.trim()),

 async loadEvents(cameraIds) {
  const response = await request(PPE_EVENTS_ENDPOINT);
  if (!response.ok) throw new Error('Event API returned HTTP ' + response.status);
  const payload = await response.json();

  const validDay = value => {
   if (typeof value !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(value)) return false;
   const date = new Date(value + 'T00:00:00Z');
   return Number.isFinite(date.getTime()) && date.toISOString().slice(0, 10) === value;
  };
  if (!payload || !validDay(payload.as_of) || !Array.isArray(payload.events)) {
   throw new Error('Expected {as_of, events} with a valid reporting date');
  }

  const allowedCameras = new Set(cameraIds);
  const seen = new Set();
  const events = payload.events.map((event, index) => {
   if (!event || typeof event.id !== 'string' || !/^[A-Za-z0-9_-]{1,64}$/.test(event.id) ||
       seen.has(event.id) || !allowedCameras.has(event.cam) ||
       !validDay(event.day) || typeof event.time !== 'string' ||
       !/^([01]\d|2[0-3]):[0-5]\d:[0-5]\d$/.test(event.time) ||
       !['no_helmet', 'no_vest'].includes(event.kind) ||
       !Number.isFinite(event.confidence) || event.confidence < 0 || event.confidence > 1 ||
       !['pending', 'confirmed', 'dismissed'].includes(event.status) ||
       !['ack', 'buffered', 'retry'].includes(event.delivery)) {
    throw new Error('Invalid or duplicate PPE event at index ' + index);
   }
   seen.add(event.id);
   const {id, day, time, cam, kind, confidence, status, delivery} = event;
   return {snapshot:event.snapshot===true,version:event.version,reviewer:event.reviewer,reviewed_at:event.reviewed_at,id, day, time, cam, kind, confidence, status, delivery,
           note: typeof event.note === 'string' ? event.note : ''};
  });
  return {as_of: payload.as_of, events};
 }
};
