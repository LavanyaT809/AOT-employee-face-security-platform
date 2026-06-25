import { useCallback, useEffect, useState } from 'react';
import {
  Alert,
  Badge,
  Button,
  Card,
  Grid,
  Group,
  Loader,
  Progress,
  Stack,
  Table,
  Text,
  TextInput,
  Title,
} from '@mantine/core';
import { IconAlertCircle, IconRefresh, IconUserPlus } from '@tabler/icons-react';
import { apiRequest } from '../../api';

const emptyForm = {
  employee_code: '',
  full_name: '',
  email: '',
  department: '',
  designation: '',
  consent_confirmed: false,
};

export default function EmployeeManagement() {
  const [employees, setEmployees] = useState([]);
  const [form, setForm] = useState(emptyForm);
  const [search, setSearch] = useState('');
  const [selectedEmployee, setSelectedEmployee] = useState(null);
  const [faceFiles, setFaceFiles] = useState([]);
  const [faceSamples, setFaceSamples] = useState([]);
  const [enrollmentResults, setEnrollmentResults] = useState([]);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [fileInputKey, setFileInputKey] = useState(0);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  const loadEmployees = useCallback(async (query) => {
    setLoading(true);
    setError('');
    try {
      const data = await apiRequest(`/api/v1/employees?limit=100&search=${encodeURIComponent(query)}`);
      setEmployees(data.items);
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadEmployees('');
  }, [loadEmployees]);

  useEffect(() => {
    let active = true;
    setFaceSamples([]);
    setEnrollmentResults([]);
    setFaceFiles([]);
    setUploadProgress(0);
    setFileInputKey((value) => value + 1);
    if (!selectedEmployee) return () => { active = false; };
    apiRequest(`/api/v1/employees/${selectedEmployee.id}/face-samples`)
      .then((samples) => { if (active) setFaceSamples(samples); })
      .catch((requestError) => { if (active) setError(requestError.message); });
    return () => { active = false; };
  }, [selectedEmployee]);

  const updateField = (field) => (event) => {
    const { value } = event.currentTarget;
    setForm((current) => ({ ...current, [field]: value }));
  };

  const updateConsent = (event) => {
    const { checked } = event.currentTarget;
    setForm((current) => ({ ...current, consent_confirmed: checked }));
  };

  const createEmployee = async (event) => {
    event.preventDefault();
    setSaving(true);
    setError('');
    setMessage('');
    try {
      const payload = Object.fromEntries(
        Object.entries(form).map(([key, value]) => [key, typeof value === 'string' ? value.trim() || null : value]),
      );
      payload.employee_code = form.employee_code.trim();
      payload.full_name = form.full_name.trim();
      const employee = await apiRequest('/api/v1/employees', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      setForm(emptyForm);
      setSelectedEmployee(employee);
      setMessage(`${employee.full_name} created. Add several face samples next.`);
      await loadEmployees('');
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setSaving(false);
    }
  };

  const enrollFace = async () => {
    if (!selectedEmployee || faceFiles.length === 0) return;
    setSaving(true);
    setError('');
    setMessage('');
    setEnrollmentResults([]);
    setUploadProgress(0);
    const results = [];
    for (let index = 0; index < faceFiles.length; index += 1) {
      const file = faceFiles[index];
      const body = new FormData();
      body.append('file', file);
      try {
        const sample = await apiRequest(
          `/api/v1/employees/${selectedEmployee.id}/face-samples`,
          { method: 'POST', body },
        );
        results.push({
          name: file.name,
          accepted: true,
          detail: `Accepted · quality ${Math.round((sample.quality_score ?? 0) * 100)}% · liveness ${Math.round((sample.liveness_score ?? 0) * 100)}%`,
        });
      } catch (requestError) {
        results.push({ name: file.name, accepted: false, detail: requestError.message });
      }
      setEnrollmentResults([...results]);
      setUploadProgress(Math.round(((index + 1) / faceFiles.length) * 100));
    }
    try {
      const samples = await apiRequest(`/api/v1/employees/${selectedEmployee.id}/face-samples`);
      setFaceSamples(samples);
      setMessage(`${results.filter((result) => result.accepted).length} of ${results.length} images accepted. ${samples.length} active face samples are now stored.`);
    } catch (requestError) {
      setError(requestError.message);
    }
    setFaceFiles([]);
    setFileInputKey((value) => value + 1);
    setSaving(false);
  };

  const deactivate = async (employee) => {
    if (!window.confirm(`Deactivate ${employee.full_name}?`)) return;
    try {
      await apiRequest(`/api/v1/employees/${employee.id}`, { method: 'DELETE' });
      if (selectedEmployee?.id === employee.id) setSelectedEmployee(null);
      await loadEmployees(search);
    } catch (requestError) {
      setError(requestError.message);
    }
  };

  const purgeBiometrics = async (employee) => {
    if (!window.confirm(`Permanently purge stored biometric images and embeddings for ${employee.full_name}?`)) return;
    try {
      await apiRequest(`/api/v1/employees/${employee.id}/biometrics`, { method: 'DELETE' });
      setMessage(`Biometric samples purged for ${employee.full_name}.`);
    } catch (requestError) {
      setError(requestError.message);
    }
  };

  return (
    <Stack gap="lg">
      {(error || message) && (
        <Alert color={error ? 'red' : 'teal'} icon={<IconAlertCircle size={18} />}>
          {error || message}
        </Alert>
      )}
      <Grid>
        <Grid.Col span={{ base: 12, lg: 5 }}>
          <Card withBorder radius="lg" padding="lg">
            <Title order={3} mb="md">Register employee</Title>
            <form onSubmit={createEmployee}>
              <Stack>
                <TextInput required label="Employee code" placeholder="EMP-001" value={form.employee_code} onChange={updateField('employee_code')} />
                <TextInput required label="Full name" value={form.full_name} onChange={updateField('full_name')} />
                <TextInput type="email" label="Work email" value={form.email} onChange={updateField('email')} />
                <TextInput label="Department" value={form.department} onChange={updateField('department')} />
                <TextInput label="Designation" value={form.designation} onChange={updateField('designation')} />
                <label><input type="checkbox" checked={form.consent_confirmed} onChange={updateConsent} /> <Text span size="sm">Employee biometric consent has been recorded</Text></label>
                <Button type="submit" loading={saving} leftSection={<IconUserPlus size={18} />}>Create employee</Button>
              </Stack>
            </form>
          </Card>
        </Grid.Col>
        <Grid.Col span={{ base: 12, lg: 7 }}>
          <Card withBorder radius="lg" padding="lg" h="100%">
            <Title order={3}>Face enrollment</Title>
            <Text c="dimmed" size="sm" mb="lg">
              Select an active employee, then add 5–10 clear, consented photographs with varied angles and lighting.
            </Text>
            {selectedEmployee ? (
              <Stack>
                <Group justify="space-between">
                  <div>
                    <Text fw={700}>{selectedEmployee.full_name}</Text>
                    <Text size="sm" c="dimmed">{selectedEmployee.employee_code}</Text>
                  </div>
                  <Group gap="xs">
                    <Badge color="teal">Selected</Badge>
                    <Badge color={faceSamples.length >= 5 ? 'green' : 'orange'}>{faceSamples.length}/5 minimum</Badge>
                  </Group>
                </Group>
                <input
                  key={fileInputKey}
                  type="file"
                  accept="image/jpeg,image/png,image/webp"
                  multiple
                  capture="user"
                  onChange={(event) => setFaceFiles(Array.from(event.target.files || []))}
                />
                <Text size="sm">{faceFiles.length ? `${faceFiles.length} image(s) selected` : 'Choose several images together, or add another batch later.'}</Text>
                <Button disabled={faceFiles.length === 0} loading={saving} onClick={enrollFace}>Validate and enroll selected faces</Button>
                {saving && <Progress value={uploadProgress} animated />}
                {enrollmentResults.map((result) => (
                  <Alert key={`${result.name}-${result.detail}`} color={result.accepted ? 'green' : 'red'}>
                    <Text fw={600} size="sm">{result.name}</Text>
                    <Text size="xs">{result.detail}</Text>
                  </Alert>
                ))}
                {faceSamples.length > 0 && (
                  <Stack gap={4}>
                    <Text fw={600} size="sm">Stored samples</Text>
                    {faceSamples.map((sample, index) => (
                      <Text key={sample.id} size="xs" c="dimmed">
                        Sample {faceSamples.length - index} · quality {Math.round((sample.quality_score ?? 0) * 100)}% · liveness {Math.round((sample.liveness_score ?? 0) * 100)}% · {new Date(sample.captured_at).toLocaleString()}
                      </Text>
                    ))}
                  </Stack>
                )}
                <Text size="xs" c="dimmed">The server rejects blurred, dark, duplicate, missing-face, and multiple-face images.</Text>
              </Stack>
            ) : (
              <Alert color="blue">Select an employee from the directory below.</Alert>
            )}
          </Card>
        </Grid.Col>
      </Grid>

      <Card withBorder radius="lg" padding="lg">
        <Group justify="space-between" mb="md">
          <Title order={3}>Employee directory</Title>
          <Group>
            <TextInput placeholder="Search employees" value={search} onChange={(event) => setSearch(event.currentTarget.value)} onKeyDown={(event) => event.key === 'Enter' && loadEmployees(search)} />
            <Button variant="light" onClick={() => loadEmployees(search)} leftSection={<IconRefresh size={16} />}>Search</Button>
          </Group>
        </Group>
        {loading ? <Loader /> : (
          <Table.ScrollContainer minWidth={760}>
            <Table striped highlightOnHover>
              <Table.Thead><Table.Tr><Table.Th>Code</Table.Th><Table.Th>Name</Table.Th><Table.Th>Department</Table.Th><Table.Th>Designation</Table.Th><Table.Th>Status</Table.Th><Table.Th>Actions</Table.Th></Table.Tr></Table.Thead>
              <Table.Tbody>
                {employees.map((employee) => (
                  <Table.Tr key={employee.id}>
                    <Table.Td>{employee.employee_code}</Table.Td>
                    <Table.Td>{employee.full_name}</Table.Td>
                    <Table.Td>{employee.department || '—'}</Table.Td>
                    <Table.Td>{employee.designation || '—'}</Table.Td>
                    <Table.Td><Badge color={employee.status === 'active' ? 'teal' : 'gray'}>{employee.status}</Badge></Table.Td>
                    <Table.Td>
                      <Group gap="xs">
                        <Button size="xs" variant="light" onClick={() => setSelectedEmployee(employee)}>Enroll face</Button>
                        <Button size="xs" color="orange" variant="subtle" onClick={() => purgeBiometrics(employee)}>Purge biometrics</Button>
                        <Button size="xs" color="red" variant="subtle" onClick={() => deactivate(employee)}>Deactivate</Button>
                      </Group>
                    </Table.Td>
                  </Table.Tr>
                ))}
              </Table.Tbody>
            </Table>
          </Table.ScrollContainer>
        )}
      </Card>
    </Stack>
  );
}
