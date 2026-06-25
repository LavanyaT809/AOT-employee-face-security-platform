import { useCallback, useEffect, useState } from 'react';
import { Alert, Badge, Button, Card, Group, Loader, Modal, Select, Stack, Table, Text, Textarea, Title } from '@mantine/core';
import { apiBlob, apiRequest } from '../../api';
import { useAuth } from '../../auth-context';

export default function EventHistory({ refreshKey = 0 }) {
  const { user } = useAuth();
  const canReview = ['admin', 'operator'].includes(user.role);
  const [events, setEvents] = useState([]);
  const [type, setType] = useState(null);
  const [selected, setSelected] = useState(null);
  const [notes, setNotes] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  const [evidenceUrl, setEvidenceUrl] = useState('');

  const loadEvents = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const query = type ? `?event_type=${type}&limit=100` : '?limit=100';
      const data = await apiRequest(`/api/v1/events${query}`);
      setEvents(data.items);
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
    }
  }, [type]);

  useEffect(() => { loadEvents(); }, [refreshKey, loadEvents]);

  useEffect(() => {
    let active = true;
    let objectUrl = '';
    setEvidenceUrl('');
    if (selected?.has_evidence) {
      apiBlob(`/api/v1/events/${selected.id}/evidence`)
        .then((blob) => {
          objectUrl = URL.createObjectURL(blob);
          if (active) setEvidenceUrl(objectUrl);
        })
        .catch((requestError) => active && setError(requestError.message));
    }
    return () => {
      active = false;
      if (objectUrl) URL.revokeObjectURL(objectUrl);
    };
  }, [selected]);

  const resolveEvent = async () => {
    try {
      await apiRequest(`/api/v1/events/${selected.id}/review`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ review_status: 'resolved', notes }),
      });
      setSelected(null);
      setNotes('');
      await loadEvents();
    } catch (requestError) {
      setError(requestError.message);
    }
  };

  return (
    <Card withBorder radius="lg" padding="lg">
      <Group justify="space-between" mb="md">
        <div><Title order={3}>Security event history</Title><Text size="sm" c="dimmed">Persistent recognition and intrusion records</Text></div>
        <Group>
          <Select clearable placeholder="All event types" value={type} onChange={setType} data={[{ value: 'intruder', label: 'Intruders' }, { value: 'recognized', label: 'Recognized employees' }]} />
          <Button variant="light" onClick={loadEvents}>Refresh</Button>
        </Group>
      </Group>
      {error && <Alert color="red" mb="md">{error}</Alert>}
      {loading ? <Loader /> : (
        <Table.ScrollContainer minWidth={850}>
          <Table striped highlightOnHover>
            <Table.Thead><Table.Tr><Table.Th>Time</Table.Th><Table.Th>Location</Table.Th><Table.Th>Type</Table.Th><Table.Th>Identity</Table.Th><Table.Th>Similarity</Table.Th><Table.Th>Alert</Table.Th><Table.Th>Review</Table.Th><Table.Th>Action</Table.Th></Table.Tr></Table.Thead>
            <Table.Tbody>
              {events.map((event) => (
                <Table.Tr key={event.id}>
                  <Table.Td>{new Date(event.detected_at).toLocaleString()}</Table.Td>
                  <Table.Td>{event.camera_location || 'Unspecified'}</Table.Td>
                  <Table.Td><Badge color={['intruder', 'spoof_attempt'].includes(event.event_type) ? 'red' : 'teal'}>{event.event_type}</Badge></Table.Td>
                  <Table.Td>{event.employee_name ? `${event.employee_name} (${event.employee_code})` : 'Unknown person'}</Table.Td>
                  <Table.Td>{event.confidence == null ? '—' : `${Math.round(event.confidence * 100)}%`}</Table.Td>
                  <Table.Td><Badge variant="light" color={event.notification_status === 'failed' ? 'red' : event.notification_status === 'sent' ? 'green' : 'gray'}>{event.notification_status}</Badge></Table.Td>
                  <Table.Td><Badge variant="light">{event.review_status}</Badge></Table.Td>
                  <Table.Td><Button size="xs" variant="light" onClick={() => { setSelected(event); setNotes(event.notes || ''); }}>{canReview ? 'Review' : 'View'}</Button></Table.Td>
                </Table.Tr>
              ))}
            </Table.Tbody>
          </Table>
        </Table.ScrollContainer>
      )}
      <Modal opened={Boolean(selected)} onClose={() => setSelected(null)} title="Review security event" centered>
        {selected && <Stack>
          <Text><strong>Type:</strong> {selected.event_type}</Text>
          <Text><strong>Detected:</strong> {new Date(selected.detected_at).toLocaleString()}</Text>
          <Text><strong>Camera:</strong> {selected.camera_location || 'Unspecified'}</Text>
          <Text><strong>Owner alert:</strong> {selected.notification_status} ({selected.notification_attempts} attempt(s))</Text>
          {selected.has_evidence && (evidenceUrl ? <img src={evidenceUrl} alt="Security evidence" style={{ width: '100%', borderRadius: 8 }} /> : <Loader size="sm" />)}
          <Textarea disabled={!canReview} label="Review notes" value={notes} onChange={(event) => setNotes(event.currentTarget.value)} minRows={3} />
          {canReview && <Button onClick={resolveEvent}>Mark resolved</Button>}
        </Stack>}
      </Modal>
    </Card>
  );
}
