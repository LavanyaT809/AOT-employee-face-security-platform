import { Component } from 'react';
import { Alert, Button, Container, Stack, Title } from '@mantine/core';

export default class ErrorBoundary extends Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false };
  }

  static getDerivedStateFromError() {
    return { hasError: true };
  }

  componentDidCatch(error, info) {
    console.error('Dashboard component error', error, info);
  }

  render() {
    if (this.state.hasError) {
      return (
        <Container size="sm" py="xl">
          <Stack>
            <Title order={2}>This section could not be displayed</Title>
            <Alert color="red">Your data is safe. Reload the application to recover, then report the console error if the problem returns.</Alert>
            <Button onClick={() => window.location.reload()}>Reload application</Button>
          </Stack>
        </Container>
      );
    }
    return this.props.children;
  }
}
