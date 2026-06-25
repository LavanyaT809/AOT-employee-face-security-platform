import { useState } from 'react';
import { Alert, Button, Card, Container, PasswordInput, Stack, Text, TextInput, Title } from '@mantine/core';
import { IconLock } from '@tabler/icons-react';
import { Navigate, useNavigate } from 'react-router-dom';
import { useAuth } from '../../auth-context';
import classes from './Login.module.css';

export default function Login() {
  const { user, loading, login } = useAuth();
  const navigate = useNavigate();
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  if (user) return <Navigate to="/dashboard" replace />;

  const submit = async (event) => {
    event.preventDefault();
    setError('');
    try {
      await login(username, password);
      navigate('/dashboard', { replace: true });
    } catch (requestError) {
      setError(requestError.message);
    }
  };

  return (
    <div className={classes.page}>
      <Container size={460}>
        <Card withBorder radius="xl" padding="xl" className={classes.card}>
          <Text c="teal" fw={800} size="sm">AOT SECURITY PLATFORM</Text>
          <Title order={1} mt="xs">Secure sign in</Title>
          <Text c="dimmed" mb="xl">Use an administrator, operator, or auditor account.</Text>
          {error && <Alert color="red" mb="md">{error}</Alert>}
          <form onSubmit={submit}>
            <Stack>
              <TextInput required label="Username" autoComplete="username" value={username} onChange={(event) => setUsername(event.currentTarget.value)} />
              <PasswordInput required label="Password" autoComplete="current-password" value={password} onChange={(event) => setPassword(event.currentTarget.value)} />
              <Button type="submit" loading={loading} leftSection={<IconLock size={18} />}>Sign in</Button>
            </Stack>
          </form>
          <Text size="xs" c="dimmed" mt="xl">Access is logged. Contact the system administrator if you do not have an account.</Text>
        </Card>
      </Container>
    </div>
  );
}
