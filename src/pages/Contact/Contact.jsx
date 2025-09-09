
import React from 'react';
import {
  Container,
  Title,
  Text,
  SimpleGrid,
  Card,
  TextInput,
  Textarea,
  Button,
  Group,
} from '@mantine/core';
import { IconMapPin, IconMail, IconPhone } from '@tabler/icons-react';
import styles from './Contact.module.css';

const Contact = () => {
  return (
    <div className={styles.contactPage}>
      <Container fluid py="xl">
        <div className={styles.header}>
          <Title order={1} className={styles.title}>
            Get in Touch
          </Title>
          <Text className={styles.subtitle}>
            We're here to help you secure your future. Send us a message or find
            us on the map.
          </Text>
        </div>

        <SimpleGrid cols={{ base: 1, md: 2 }} spacing="xl" mt="xl">
          <Card shadow="md" radius="md" padding="xl" className={styles.card}>
            <Title order={3}>Send us a Message</Title>
            <form>
              <TextInput label="Full Name" placeholder="Your full name" required mt="md" />
              <TextInput
                label="Email Address"
                placeholder="your.email@provider.com"
                required
                mt="md"
              />
              <TextInput label="Subject" placeholder="Subject" required mt="md" />
              <Textarea
                label="Message"
                placeholder="Your message"
                required
                minRows={4}
                mt="md"
              />
              <Button type="submit" fullWidth mt="xl" className={styles.submitButton}>
                Submit Message
              </Button>
            </form>
          </Card>

          <div>
            <Card shadow="md" radius="md" padding="xl" className={styles.card}>
              <Title order={3}>Our Details</Title>
              <Group mt="md">
                <IconMapPin />
                <Text>
                  A-102, Indravan CHS Ltd, Plot 206, Road No.12, Sector 4, New Panvel, Navi Mumbai - 410206
                </Text>
              </Group>
              <Group mt="md">
                <IconMail />
                <Text>kishor@aotsolutions.in</Text>
              </Group>
              <Group mt="md">
                <IconPhone />
                <Text>+91 7755 916 915</Text>
              </Group>
            </Card>
            <Card shadow="md" radius="md" mt="xl" className={styles.mapCard}>
              <iframe
                src="https://maps.google.com/maps?q=A-102%2C%20Indravan%20CHS%20Ltd%2C%20Plot%20206%2C%20Road%20No.12%2C%20Sector%204%2C%20New%20Panvel%2C%20Navi%20Mumbai%20-%20410206&t=&z=13&ie=UTF8&iwloc=&output=embed"
                width="100%"
                height="300"
                style={{ border: 0 }}
                allowFullScreen=""
                loading="lazy"
                referrerPolicy="no-referrer-when-downgrade"
              ></iframe>
            </Card>
          </div>
        </SimpleGrid>
      </Container>
    </div>
  );
};

export default Contact;
