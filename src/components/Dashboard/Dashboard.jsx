
import React, { useState } from 'react';
import {
  Title,
  Button,
  Grid,
  Card,
  Text,
  Group,
  ScrollArea,
  Container,
  Avatar,
} from '@mantine/core';
import {
  IconAlertTriangle,
  IconBan,
  IconDeviceAnalytics,
  IconCheck,
  IconExclamationCircle,
  IconDeviceDesktop,
} from '@tabler/icons-react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  LineChart,
  Line,
  ResponsiveContainer,
} from 'recharts';
import { LiveCameraFeed } from './LiveCameraFeed'; // Import the new component
import classes from './Dashboard.module.css';

// Mock Data
const alertsData = [
  {
    id: 1,
    icon: <IconExclamationCircle size={24} color="#FFA500" />,
    text: 'Behavioral Anomaly: Access granted to Dr. Jane Doe at unusual time (2 AM).',
    time: '8:43:30 AM',
    type: 'warning',
  },
  {
    id: 2,
    icon: <IconCheck size={24} color="#28A745" />,
    text: 'John Smith granted access to the room.',
    time: '8:43:35 AM',
    type: 'success',
  },
  {
    id: 3,
    icon: <IconCheck size={24} color="#28A745" />,
    text: 'Dr. Jane Doe granted access to the room.',
    time: '8:43:40 AM',
    type: 'success',
  },
  {
    id: 4,
    icon: <IconAlertTriangle size={24} color="#DC3545" />,
    text: 'Unauthorized person detected at main entrance!',
    time: '8:43:45 AM',
    type: 'error',
  },
  {
    id: 5,
    icon: <IconAlertTriangle size={24} color="#DC3545" />,
    text: 'Unauthorized person detected at main entrance!',
    time: '8:43:50 AM',
    type: 'error',
  },
];

const personnelData = [
  { name: 'Dr. Jane Doe', role: 'Surgeon', avatar: 'JD', color: '#A0D911' },
  { name: 'John Smith', role: 'Nurse', avatar: 'JS', color: '#FFC107' },
  { name: 'Emily White', role: 'Lab Tech', avatar: 'EW', color: '#69B1FF' },
  { name: 'Dr. Alex Chen', role: 'Cardiologist', avatar: 'AC', color: '#B37FEB' },
];

const alertsPerDayData = [
  { name: 'Mon', TotalAlerts: 12 },
  { name: 'Tue', TotalAlerts: 19 },
  { name: 'Wed', TotalAlerts: 3 },
  { name: 'Thu', TotalAlerts: 5 },
  { name: 'Fri', TotalAlerts: 2 },
  { name: 'Sat', TotalAlerts: 9 },
  { name: 'Sun', TotalAlerts: 4 },
];

const alertsByHourData = [
  { name: '12 AM', HourlyAlerts: 8 },
  { name: '3 AM', HourlyAlerts: 6 },
  { name: '6 AM', HourlyAlerts: 9 },
  { name: '9 AM', HourlyAlerts: 7 },
  { name: '12 PM', HourlyAlerts: 10 },
  { name: '3 PM', HourlyAlerts: 8 },
  { name: '6 PM', HourlyAlerts: 9 },
  { name: '9 PM', HourlyAlerts: 7 },
];

const Dashboard = () => {
  const [alerts, setAlerts] = useState(alertsData);

  return (
    <div className={classes.dashboardContainer}>
      <Container fluid>
        {/* Header */}
        <div className={classes.header}>
          <div>
            <Title order={1} className={classes.mainTitle}>
              IoT Solutions Dashboard
            </Title>
            <Text c="dimmed">Real-time monitoring and advanced security analytics</Text>
          </div>
          <Group>
            <Button color="red" radius="md" leftSection={<IconAlertTriangle size={16} />}>
              Simulate Intruder
            </Button>
            <Button color="yellow" radius="md" leftSection={<IconBan size={16} />}>
              Simulate No Coat
            </Button>
            <Button color="grape" radius="md" leftSection={<IconDeviceAnalytics size={16} />}>
              Simulate Anomaly
            </Button>
            <Button
              color="orange"
              radius="md"
              leftSection={<IconDeviceDesktop size={16} />}
            >
              Simulate Device
            </Button>
          </Group>
        </div>

        {/* Main Content */}
        <Grid gutter="xl" mt="xl">
          {/* Left Column */}
          <Grid.Col span={{ base: 12, lg: 8 }}>
            <Grid gutter="xl">
              {/* Live Camera */}
              <Grid.Col span={12}>
                <Card withBorder radius="lg" padding="xl" className={classes.card}>
                  <Title order={3} mb="md">Live Camera Feed</Title>
                  <LiveCameraFeed />
                </Card>
              </Grid.Col>

              {/* Historical Trends */}
              <Grid.Col span={12}>
                <Card withBorder radius="lg" padding="xl" className={classes.card}>
                  <Title order={3} mb="xl">Historical Trends</Title>
                  <Grid>
                    <Grid.Col span={{ base: 12, md: 6 }}>
                      <Text align="center" fw={500}>Alerts Per Day</Text>
                      <ResponsiveContainer width="100%" height={200}>
                        <BarChart data={alertsPerDayData}>
                          <XAxis dataKey="name" tickLine={false} axisLine={false} />
                          <YAxis allowDecimals={false} tickLine={false} axisLine={false} />
                          <Tooltip />
                          <Bar dataKey="TotalAlerts" fill="#8884d8" />
                        </BarChart>
                      </ResponsiveContainer>
                    </Grid.Col>
                    <Grid.Col span={{ base: 12, md: 6 }}>
                      <Text align="center" fw={500}>Alerts by Hour</Text>
                      <ResponsiveContainer width="100%" height={200}>
                        <LineChart data={alertsByHourData}>
                          <XAxis dataKey="name" tickLine={false} axisLine={false} />
                          <YAxis allowDecimals={false} tickLine={false} axisLine={false} />
                          <Tooltip />
                          <Line type="monotone" dataKey="HourlyAlerts" stroke="#FFC658" strokeWidth={2} />
                        </LineChart>
                      </ResponsiveContainer>
                    </Grid.Col>
                  </Grid>
                </Card>
              </Grid.Col>
              
              {/* Authorized Personnel */}
              <Grid.Col span={12}>
                <Card withBorder radius="lg" padding="xl" className={classes.card}>
                    <Title order={3} mb="xl">Authorized Personnel</Title>
                    <Group justify="space-around">
                        {personnelData.map((person) => (
                            <div key={person.name} className={classes.personnelItem}>
                                <Avatar src={person.avatar} size={80} radius="50%" style={{ backgroundColor: person.color }}>
                                  {person.avatar}
                                </Avatar>
                                <Text align="center" mt="sm" fw={500}>{person.name}</Text>
                                <Text align="center" size="sm" c="dimmed">{person.role}</Text>
                            </div>
                        ))}
                    </Group>
                </Card>
              </Grid.Col>

            </Grid>
          </Grid.Col>

          {/* Right Column (Alerts) */}
          <Grid.Col span={{ base: 12, lg: 4 }}>
            <Card withBorder radius="lg" padding="xl" className={classes.card} style={{ height: '100%' }}>
              <Title order={3} mb="md">Real-time Alerts</Title>
              <ScrollArea style={{ height: 'calc(100vh - 220px)' }}>
                {alerts.map((alert) => (
                  <div key={alert.id} className={`${classes.alertItem} ${classes[alert.type]}`}>
                     <div className={classes.alertIcon}>{alert.icon}</div>
                    <div className={classes.alertContent}>
                      <Text size="sm">{alert.text}</Text>
                      <Text size="xs" c="dimmed" mt={4}>{alert.time}</Text>
                    </div>
                  </div>
                ))}
              </ScrollArea>
            </Card>
          </Grid.Col>
        </Grid>
      </Container>
    </div>
  );
};

export default Dashboard;
