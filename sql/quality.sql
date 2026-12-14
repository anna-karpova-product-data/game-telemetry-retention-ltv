SELECT 'event_before_registration' issue, e.event_id id FROM events e JOIN players p USING(player_id) WHERE e.event_time<p.registered_at
UNION ALL SELECT 'transaction_before_registration', t.transaction_id FROM transactions t JOIN players p USING(player_id) WHERE t.occurred_at<p.registered_at
UNION ALL SELECT 'invalid_refund', r.transaction_id FROM transactions r LEFT JOIN transactions p ON r.original_transaction_id=p.transaction_id WHERE r.kind='refund' AND (p.kind IS NOT 'purchase' OR p.player_id<>r.player_id OR r.occurred_at<p.occurred_at)
UNION ALL SELECT 'refund_exceeds_purchase', p.transaction_id FROM transactions p JOIN transactions r ON r.original_transaction_id=p.transaction_id WHERE p.kind='purchase' GROUP BY p.transaction_id HAVING -SUM(r.amount_cents)>p.amount_cents
UNION ALL SELECT 'match_without_end', s.event_id FROM events s WHERE s.event_type='match_start' AND NOT EXISTS (SELECT 1 FROM events e WHERE e.match_id=s.match_id AND e.player_id=s.player_id AND e.event_type='match_end' AND e.event_time>=s.event_time)
UNION ALL SELECT 'match_missing_opponent', event_id FROM events WHERE event_type LIKE 'match_%' AND opponent_type IS NULL;
