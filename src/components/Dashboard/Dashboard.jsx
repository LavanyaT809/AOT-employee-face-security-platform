import { useCallback, useEffect, useState } from 'react';
import {
  Alert,
  Badge,
  Button,
  Card,
  Container,
  Grid,
  Group,
  Loader,
  Modal,
  SimpleGrid,
  Stack,
  Tabs,
  Text,
  ThemeIcon,
  Title,
} from '@mantine/core';
import {
  IconAlertTriangle,
  IconCamera,
  IconChartBar,
  IconCheck,
  IconClock,
  IconHistory,
  IconShieldCheck,
  IconUsers,
  IconLogout,
} from '@tabler/icons-react';
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { apiRequest } from '../../api';
import EmployeeManagement from './EmployeeManagement';
import EventHistory from './EventHistory';
import LiveCameraFeed from './LiveCameraFeed';
import classes from './Dashboard.module.css';
import { useAuth } from '../../auth-context';

const emptySummary = {
  active_employees: 0,
  total_events: 0,
  intruders_today: 0,
  recognized_today: 0,
  pending_review: 0,
  daily_trend: [],
  hourly_trend: [],
};

function MetricCard({ label, value, color, icon }) {
  return (
    <Card withBorder radius="lg" padding="lg" className={classes.metricCard}>
      <Group justify="space-between">
        <div><Text c="dimmed" size="sm" fw={600}>{label}</Text><Text size="xl" fw={800}>{value}</Text></div>
        <ThemeIcon color={color} variant="light" size={44} radius="md">{icon}</ThemeIcon>
      </Group>
    </Card>
  );
}

export default function Dashboard() {
  const { user, logout } = useAuth();
  const [summary, setSummary] = useState(emptySummary);
  const [summaryLoading, setSummaryLoading] = useState(true);
  const [error, setError] = useState('');
  const [latestResult, setLatestResult] = useState(null);
  const [alertImage, setAlertImage] = useState(null);
  const [alertOpen, setAlertOpen] = useState(false);
  const [refreshKey, setRefreshKey] = useState(0);

  const loadSummary = useCallback(async () => {
    try {
      setSummary(await apiRequest('/api/v1/analytics/summary'));
      setError('');
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setSummaryLoading(false);
    }
  }, []);

  useEffect(() => { loadSummary(); }, [loadSummary, refreshKey]);

  const handleResult = (result) => {
    setLatestResult(result);
    if (['intruder', 'spoof'].includes(result?.status)) {
      setAlertImage(result.image_base64);
      setAlertOpen(true);
    }
    if (result?.event_id) setRefreshKey((value) => value + 1);
  };

  return (
    <div className={classes.dashboardContainer}>
      <Container fluid size="xl">
        <div className={classes.header}>
          <div><Badge color="teal" variant="light" mb="xs">AOT SECURITY PLATFORM</Badge><Title order={1} className={classes.mainTitle}>Operations control center</Title><Text c="dimmed">Employee identity, evidence review, and security analytics</Text></div>
          <Group><Badge color="green" size="lg" variant="dot">{user.full_name} · {user.role}</Badge><Badge color={summary.pending_review ? 'red' : 'gray'} size="lg">{summary.pending_review} pending reviews</Badge><Button variant="subtle" color="gray" onClick={logout} leftSection={<IconLogout size={17} />}>Sign out</Button></Group>
        </div>

        {error && <Alert color="red" mb="lg">Backend connection failed: {error}</Alert>}
        {summaryLoading ? <Loader /> : (
          <SimpleGrid cols={{ base: 1, sm: 2, lg: 5 }} mb="xl">
            <MetricCard label="Active employees" value={summary.active_employees} color="teal" icon={<IconUsers size={24} />} />
            <MetricCard label="Recognized today" value={summary.recognized_today} color="green" icon={<IconShieldCheck size={24} />} />
            <MetricCard label="Intruders today" value={summary.intruders_today} color="red" icon={<IconAlertTriangle size={24} />} />
            <MetricCard label="Pending review" value={summary.pending_review} color="orange" icon={<IconClock size={24} />} />
            <MetricCard label="Total events" value={summary.total_events} color="blue" icon={<IconHistory size={24} />} />
          </SimpleGrid>
        )}

        <Tabs defaultValue="overview" variant="pills" radius="md">
          <Tabs.List mb="lg">
            <Tabs.Tab value="overview" leftSection={<IconChartBar size={17} />}>Overview</Tabs.Tab>
            {user.role === 'admin' && <Tabs.Tab value="employees" leftSection={<IconUsers size={17} />}>Employees</Tabs.Tab>}
            <Tabs.Tab value="events" leftSection={<IconHistory size={17} />}>Event history</Tabs.Tab>
          </Tabs.List>

          <Tabs.Panel value="overview">
            <Grid gutter="lg">
              <Grid.Col span={{ base: 12, lg: 7 }}>
                <Card withBorder radius="lg" padding="lg" className={classes.card}>
                  <Group justify="space-between" mb="md"><div><Title order={3}>Live verification</Title><Text size="sm" c="dimmed">Capture a frame for FaceNet recognition</Text></div><ThemeIcon variant="light" size="lg"><IconCamera /></ThemeIcon></Group>
                  {user.role === 'auditor' ? <Alert color="blue">Auditors have read-only access. Live verification requires operator permission.</Alert> : <LiveCameraFeed onResult={handleResult} />}
                  {latestResult && (
                    <Alert mt="md" color={latestResult.status === 'employee' ? 'teal' : latestResult.status === 'intruder' ? 'red' : 'gray'} icon={latestResult.status === 'employee' ? <IconCheck size={18} /> : <IconAlertTriangle size={18} />}>
                      {latestResult.status === 'employee'
                        ? `${latestResult.name} recognized at ${Math.round(latestResult.similarity * 100)}% similarity.`
                        : latestResult.status === 'spoof'
                          ? `Possible presentation attack detected at ${Math.round(latestResult.liveness_score * 100)}% liveness confidence.`
                          : latestResult.status === 'intruder'
                            ? `Unknown person detected${latestResult.alert_suppressed ? '; duplicate alert suppressed.' : '.'}`
                          : latestResult.message || 'No face detected.'}
                    </Alert>
                  )}
                </Card>
              </Grid.Col>
              <Grid.Col span={{ base: 12, lg: 5 }}>
                <Card withBorder radius="lg" padding="lg" h="100%" className={classes.card}>
                  <Title order={3}>Seven-day activity</Title><Text size="sm" c="dimmed" mb="lg">Real events from the database</Text>
                  <div className={classes.chartContainer}>
                    <ResponsiveContainer width="100%" height="100%">
                      <LineChart data={summary.daily_trend} margin={{ top: 5, right: 8, left: -20, bottom: 5 }}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#e9ecef" />
                        <XAxis dataKey="label" tickFormatter={(value) => value.slice(5)} fontSize={11} />
                        <YAxis allowDecimals={false} fontSize={11} />
                        <Tooltip /><Legend />
                        <Line type="monotone" dataKey="recognized" stroke="#0ca678" strokeWidth={2} />
                        <Line type="monotone" dataKey="intruders" stroke="#fa5252" strokeWidth={2} />
                      </LineChart>
                    </ResponsiveContainer>
                  </div>
                </Card>
              </Grid.Col>
              <Grid.Col span={12}><EventHistory refreshKey={refreshKey} /></Grid.Col>
            </Grid>
          </Tabs.Panel>
          {user.role === 'admin' && <Tabs.Panel value="employees"><EmployeeManagement /></Tabs.Panel>}
          <Tabs.Panel value="events"><EventHistory refreshKey={refreshKey} /></Tabs.Panel>
        </Tabs>
      </Container>

      <Modal opened={alertOpen} onClose={() => setAlertOpen(false)} title={latestResult?.status === 'spoof' ? 'Possible spoof attempt' : 'Intruder detected'} centered size="lg">
        <Stack><Text fw={600}>{latestResult?.status === 'spoof' ? 'A possible photo or screen replay attack was added to the review queue.' : 'An unknown face was recorded and added to the review queue.'}</Text>{alertImage && <img src={`data:image/jpeg;base64,${alertImage}`} alt="Detected security event" className={classes.evidenceImage} />}</Stack>
      </Modal>
    </div>
  );
}
