/* Explicit event-record simulation. Not raw sensor telemetry or a safety standard. */
window.DECK_FIXTURE = Object.freeze({
 version:'demo-v1', period:'2026-09-05—2026-09-11 · SGT',
 status:'simulated; deterministic prototype; no live model',
 points:[{id:'A / T-03',events:8,minutes:240,complete:true},{id:'C / T-02',events:7,minutes:70,complete:true},{id:'D / T-05',events:1,minutes:180,complete:true},{id:'E / T-01',events:null,minutes:null,complete:false}],
 aEvents:[{time:'09/05 06:15',hour:6,minutes:20},{time:'09/06 07:20',hour:7,minutes:25},{time:'09/07 06:25',hour:6,minutes:35},{time:'09/08 08:10',hour:8,minutes:40},{time:'09/09 06:30',hour:6,minutes:30},{time:'09/10 07:30',hour:7,minutes:30},{time:'09/10 15:10',hour:15,minutes:25},{time:'09/11 18:20',hour:18,minutes:35}],
 before:{events:14,minutes:420,period:'08/29—09/04'}, after:{events:8,minutes:240,period:'09/05—09/11'}
});
