
import { useState, useRef, useEffect } from 'react';
import { Paper, Button, Text, Group } from '@mantine/core';
import classes from './LiveCameraFeed.module.css';

export function LiveCameraFeed() {
  const [stream, setStream] = useState(null);
  const videoRef = useRef(null);

  const handleRequestAccess = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: true });
      setStream(stream);
    } catch (error) {
      console.error("Error accessing camera:", error);
    }
  };

  const handleStopAccess = () => {
    if (stream) {
      stream.getTracks().forEach((track) => track.stop());
      setStream(null);
    }
  };

  useEffect(() => {
    if (stream && videoRef.current) {
      videoRef.current.srcObject = stream;
    }
  }, [stream]);

  return (
    <div>
      <Paper className={classes.cameraFeed}>
        {stream ? (
          <video ref={videoRef} autoPlay playsInline className={classes.video} />
        ) : (
          <div style={{ textAlign: 'center' }}>
            <Text c="red" fw={700}>Simulated ALERT from the R&D team</Text>
          </div>
        )}
      </Paper>
      <Group justify="center" mt="md">
        {!stream ? (
          <Button onClick={handleRequestAccess} variant="light" color="teal">Enable Camera</Button>
        ) : (
          <Button onClick={handleStopAccess} variant="light" color="red">Stop Camera</Button>
        )}
      </Group>
    </div>
  );
}
