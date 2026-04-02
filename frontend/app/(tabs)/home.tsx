import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  SafeAreaView,
  RefreshControl,
  Image,
} from 'react-native';
import { useRouter } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import { useAuthStore } from '../../store/authStore';
import axios from 'axios';
import { format } from 'date-fns';

const API_URL = process.env.EXPO_PUBLIC_BACKEND_URL;

export default function HomeScreen() {
  const router = useRouter();
  const user = useAuthStore((state) => state.user);
  const [refreshing, setRefreshing] = useState(false);
  const [currentHarvest, setCurrentHarvest] = useState<any>(null);
  const [subscription, setSubscription] = useState<any>(null);
  const sessionToken = useAuthStore((state) => state.sessionToken);

  const loadData = async () => {
    try {
      const [harvestRes, subRes] = await Promise.all([
        axios.get(`${API_URL}/api/weekly-harvest/current`),
        axios.get(`${API_URL}/api/subscriptions/my`, {
          headers: { Authorization: `Bearer ${sessionToken}` },
        }),
      ]);
      setCurrentHarvest(harvestRes.data);
      setSubscription(subRes.data[0] || null);
    } catch (error) {
      console.error('Load data error:', error);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const onRefresh = async () => {
    setRefreshing(true);
    await loadData();
    setRefreshing(false);
  };

  return (
    <SafeAreaView style={styles.container}>
      <View style={styles.header}>
        <View>
          <Text style={styles.greeting}>Hello,</Text>
          <Text style={styles.userName}>{user?.name || 'Guest'}</Text>
        </View>
        <TouchableOpacity style={styles.notificationButton}>
          <Ionicons name="notifications-outline" size={24} color="#333" />
        </TouchableOpacity>
      </View>

      <ScrollView
        contentContainerStyle={styles.scrollContent}
        refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} colors={['#4CAF50']} />}
      >
        {subscription ? (
          <View style={styles.subscriptionCard}>
            <View style={styles.cardHeader}>
              <Ionicons name="checkmark-circle" size={24} color="#4CAF50" />
              <Text style={styles.cardTitle}>Active Subscription</Text>
            </View>
            <Text style={styles.subscriptionStatus}>Status: {subscription.status}</Text>
            <Text style={styles.nextDelivery}>
              Next Delivery: {subscription.next_delivery ? format(new Date(subscription.next_delivery), 'MMM dd, yyyy') : 'Not scheduled'}
            </Text>
          </View>
        ) : (
          <View style={styles.noSubscriptionCard}>
            <Ionicons name="cart-outline" size={48} color="#999" />
            <Text style={styles.noSubscriptionText}>No Active Subscription</Text>
            <TouchableOpacity
              style={styles.subscribeButton}
              onPress={() => router.push('/(tabs)/browse')}
            >
              <Text style={styles.subscribeButtonText}>Browse Plans</Text>
            </TouchableOpacity>
          </View>
        )}

        <View style={styles.sectionHeader}>
          <Text style={styles.sectionTitle}>This Week's Harvest</Text>
          <Ionicons name="leaf" size={24} color="#4CAF50" />
        </View>

        {currentHarvest && currentHarvest.products ? (
          <View style={styles.harvestGrid}>
            {currentHarvest.products.slice(0, 6).map((item: any, index: number) => (
              <View key={index} style={styles.harvestItem}>
                <View style={styles.harvestIcon}>
                  <Ionicons name="nutrition" size={32} color="#4CAF50" />
                </View>
                <Text style={styles.harvestItemName} numberOfLines={1}>
                  {item.name || 'Product'}
                </Text>
                <Text style={styles.harvestItemFarm} numberOfLines={1}>
                  {item.farm_name || 'Farm'}
                </Text>
              </View>
            ))}
          </View>
        ) : (
          <View style={styles.emptyState}>
            <Ionicons name="calendar-outline" size={48} color="#ccc" />
            <Text style={styles.emptyText}>No harvest planned for this week</Text>
          </View>
        )}

        <View style={styles.quickActions}>
          <TouchableOpacity style={styles.actionCard} onPress={() => router.push('/(tabs)/browse')}>
            <Ionicons name="apps" size={32} color="#4CAF50" />
            <Text style={styles.actionText}>Browse Plans</Text>
          </TouchableOpacity>
          <TouchableOpacity style={styles.actionCard} onPress={() => router.push('/(tabs)/orders')}>
            <Ionicons name="time" size={32} color="#FF9800" />
            <Text style={styles.actionText}>Order History</Text>
          </TouchableOpacity>
        </View>

        <View style={styles.farmStory}>
          <Text style={styles.farmStoryTitle}>Why Farm Fresh?</Text>
          <View style={styles.storyItem}>
            <Ionicons name="leaf" size={20} color="#4CAF50" />
            <Text style={styles.storyText}>100% Chemical-free produce</Text>
          </View>
          <View style={styles.storyItem}>
            <Ionicons name="people" size={20} color="#4CAF50" />
            <Text style={styles.storyText}>Direct from local farmers</Text>
          </View>
          <View style={styles.storyItem}>
            <Ionicons name="flash" size={20} color="#4CAF50" />
            <Text style={styles.storyText}>Harvested within 24 hours</Text>
          </View>
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f5f5',
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingHorizontal: 16,
    paddingVertical: 16,
    backgroundColor: '#fff',
    borderBottomWidth: 1,
    borderBottomColor: '#f0f0f0',
  },
  greeting: {
    fontSize: 14,
    color: '#666',
  },
  userName: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#333',
  },
  notificationButton: {
    padding: 8,
  },
  scrollContent: {
    padding: 16,
  },
  subscriptionCard: {
    backgroundColor: '#E8F5E9',
    borderRadius: 12,
    padding: 16,
    marginBottom: 16,
  },
  cardHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 12,
  },
  cardTitle: {
    fontSize: 18,
    fontWeight: '600',
    color: '#2E7D32',
    marginLeft: 8,
  },
  subscriptionStatus: {
    fontSize: 14,
    color: '#666',
    marginBottom: 4,
  },
  nextDelivery: {
    fontSize: 14,
    color: '#666',
  },
  noSubscriptionCard: {
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 24,
    alignItems: 'center',
    marginBottom: 16,
  },
  noSubscriptionText: {
    fontSize: 16,
    color: '#666',
    marginTop: 12,
    marginBottom: 16,
  },
  subscribeButton: {
    backgroundColor: '#4CAF50',
    paddingHorizontal: 24,
    paddingVertical: 12,
    borderRadius: 8,
  },
  subscribeButtonText: {
    color: '#fff',
    fontSize: 14,
    fontWeight: '600',
  },
  sectionHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 16,
  },
  sectionTitle: {
    fontSize: 20,
    fontWeight: '600',
    color: '#333',
  },
  harvestGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 12,
    marginBottom: 24,
  },
  harvestItem: {
    width: '31%',
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 12,
    alignItems: 'center',
  },
  harvestIcon: {
    width: 56,
    height: 56,
    borderRadius: 28,
    backgroundColor: '#E8F5E9',
    alignItems: 'center',
    justifyContent: 'center',
    marginBottom: 8,
  },
  harvestItemName: {
    fontSize: 12,
    fontWeight: '600',
    color: '#333',
    textAlign: 'center',
    marginBottom: 4,
  },
  harvestItemFarm: {
    fontSize: 10,
    color: '#999',
    textAlign: 'center',
  },
  emptyState: {
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 32,
    alignItems: 'center',
    marginBottom: 24,
  },
  emptyText: {
    fontSize: 14,
    color: '#999',
    marginTop: 12,
  },
  quickActions: {
    flexDirection: 'row',
    gap: 12,
    marginBottom: 24,
  },
  actionCard: {
    flex: 1,
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 16,
    alignItems: 'center',
  },
  actionText: {
    fontSize: 14,
    fontWeight: '600',
    color: '#333',
    marginTop: 8,
    textAlign: 'center',
  },
  farmStory: {
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 16,
  },
  farmStoryTitle: {
    fontSize: 18,
    fontWeight: '600',
    color: '#333',
    marginBottom: 16,
  },
  storyItem: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 12,
  },
  storyText: {
    fontSize: 14,
    color: '#666',
    marginLeft: 12,
  },
});
