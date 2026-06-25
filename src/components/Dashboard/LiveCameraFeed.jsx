import { useCallback, useEffect, useRef, useState } from 'react';
import { Alert, Button, Group, Text, TextInput } from '@mantine/core';
import { IconCamera, IconPlayerPlay, IconPlayerStop, IconScan } from '@tabler/icons-react';
import { apiRequest } from '../../api';

export default function LiveCameraFeed({ onResult }) {
  const videoRef = useRef(null);
  const streamRef = useRef(null);
  const submittingRef = useRef(false);
  const locationRef = useRef('Main Entrance');
  const onResultRef = useRef(onResult);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isMonitoring, setIsMonitoring] = useState(false);
  const [cameraActive, setCameraActive] = useState(false);
  const [cameraLocation, setCameraLocation] = useState('Main Entrance');
  const [error, setError] = useState('');

  useEffect(() => { onResultRef.current = onResult; }, [onResult]);

  const stopCamera = useCallback(() => {
    streamRef.current?.getTracks().forEach((track) => track.stop());
    streamRef.current = null;
    if (videoRef.current) videoRef.current.srcObject = null;
    setCameraActive(false);
  }, []);

  useEffect(() => () => stopCamera(), [stopCamera]);

  const startCamera = useCallback(async () => {
    if (streamRef.current?.active) return;
    if (!navigator.mediaDevices?.getUserMedia) {
      throw new Error('Camera access requires Chrome or Edge on localhost/127.0.0.1.');
    }
    const stream = await navigator.mediaDevices.getUserMedia({
      video: { facingMode: 'user', width: { ideal: 1280 } },
      audio: false,
    });
    streamRef.current = stream;
    const video = videoRef.current;
    if (video) {
      video.srcObject = stream;
      await video.play();
      if (video.readyState < 2) {
        await new Promise((resolve) => video.addEventListener('loadeddata', resolve, { once: true }));
      }
    }
    setCameraActive(true);
  }, []);

  const captureAndSend = useCallback(async () => {
    if (!videoRef.current?.videoWidth || submittingRef.current) return;
    submittingRef.current = true;
    setIsSubmitting(true);
    setError('');
    try {
      const canvas = document.createElement('canvas');
      canvas.width = videoRef.current.videoWidth;
      canvas.height = videoRef.current.videoHeight;
      canvas.getContext('2d').drawImage(videoRef.current, 0, 0);
      const blob = await new Promise((resolve) => canvas.toBlob(resolve, 'image/jpeg', 0.92));
      if (!blob) throw new Error('Unable to capture a camera frame.');
      const body = new FormData();
      body.append('file', blob, 'frame.jpg');
      body.append('camera_location', locationRef.current.trim() || 'Unspecified');
      const data = await apiRequest('/detect-face', { method: 'POST', body });
      onResultRef.current(data);
    } catch (requestError) {
      setError(requestError.message || 'Cannot connect to the detection service.');
    } finally {
      submittingRef.current = false;
      setIsSubmitting(false);
    }
  }, []);

  useEffect(() => {
    if (!isMonitoring) return undefined;
    captureAndSend();
    const timer = window.setInterval(captureAndSend, 4000);
    return () => window.clearInterval(timer);
  }, [captureAndSend, isMonitoring]);

  const toggleMonitoring = async () => {
    if (isMonitoring) {
      setIsMonitoring(false);
      stopCamera();
      return;
    }
    setError('');
    try {
      await startCamera();
      setIsMonitoring(true);
    } catch (cameraError) {
      stopCamera();
      setError(cameraError.name === 'NotAllowedError'
        ? 'Camera permission was denied. Allow Camera for this site in the browser address-bar settings.'
        : cameraError.message || 'Camera is unavailable or already in use.');
    }
  };

  const captureOnce = async () => {
    setError('');
    try {
      await startCamera();
      await captureAndSend();
    } catch (cameraError) {
      setError(cameraError.name === 'NotAllowedError'
        ? 'Camera permission was denied. Allow Camera for this site in the browser address-bar settings.'
        : cameraError.message || 'Camera is unavailable or already in use.');
    } finally {
      stopCamera();
    }
  };

  const updateLocation = (value) => {
    locationRef.current = value;
    setCameraLocation(value);
  };

  return (
    <div>
      <video ref={videoRef} autoPlay playsInline muted style={{ width: '100%', minHeight: 260, maxHeight: 520, objectFit: 'cover', borderRadius: 12, background: '#111' }} />
      <Text size="sm" c={cameraActive ? 'teal' : 'dimmed'} mt="xs">
        {cameraActive ? 'Camera active by operator request.' : 'Camera is off. It starts only after Capture once or Start continuous monitoring.'}
      </Text>
      <TextInput mt="md" label="Camera location" description="Saved with every SQL event and owner alert" value={cameraLocation} onChange={(event) => updateLocation(event.currentTarget.value)} disabled={isMonitoring} maxLength={200} />
      <Group mt="md">
        <Button color={isMonitoring ? 'red' : 'green'} onClick={toggleMonitoring} leftSection={isMonitoring ? <IconPlayerStop size={18} /> : <IconPlayerPlay size={18} />}>
          {isMonitoring ? 'Stop monitoring' : 'Start continuous monitoring'}
        </Button>
        <Button variant="light" loading={isSubmitting} disabled={isMonitoring} onClick={captureOnce} leftSection={isSubmitting ? <IconScan size={18} /> : <IconCamera size={18} />}>
          {isSubmitting ? 'Running FaceNet...' : 'Capture once'}
        </Button>
      </Group>
      <Text size="xs" c="dimmed" mt="xs">Continuous mode checks one frame every 4 seconds; alert cooldown prevents repeated emails.</Text>
      {error && <Alert color="red" mt="md">{error}</Alert>}
    </div>
  );
}
