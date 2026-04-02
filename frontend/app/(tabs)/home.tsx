import React, { useState, useEffect } from 'react';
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
  const [products, setProducts] = useState<any[]>([]);
  const sessionToken = useAuthStore((state) => state.sessionToken);

  const loadData = async () => {
    try {
      const [harvestRes, subRes, productsRes] = await Promise.all([
        axios.get(`${API_URL}/api/weekly-harvest/current`),
        axios.get(`${API_URL}/api/subscriptions/my`, {
          headers: { Authorization: `Bearer ${sessionToken}` },
        }),
        axios.get(`${API_URL}/api/products`),
      ]);
      setCurrentHarvest(harvestRes.data);
      setSubscription(subRes.data[0] || null);
      setProducts(productsRes.data);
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

  const getProductImage = (productName: string) => {
    const product = products.find(p => 
      p.name.toLowerCase().includes(productName.toLowerCase()) ||
      productName.toLowerCase().includes(p.name.toLowerCase())
    );
    return product?.image;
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
            <TouchableOpacity 
              style={styles.manageButton}
              onPress={() => router.push('/manage-subscription')}
            >
              <Text style={styles.manageButtonText}>Manage Subscription</Text>
            </TouchableOpacity>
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
          <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.harvestScroll}>
            {currentHarvest.products.map((item: any, index: number) => {
              const productImage = getProductImage(item.name);
              return (
                <View key={index} style={styles.harvestCard}>
                  {productImage ? (
                    <Image source={{ uri: productImage }} style={styles.harvestImage} />
                  ) : (
                    <View style={styles.harvestIconPlaceholder}>
                      <Ionicons name="nutrition" size={40} color="#4CAF50" />
                    </View>
                  )}
                  <View style={styles.harvestInfo}>
                    <Text style={styles.harvestItemName} numberOfLines={1}>
                      {item.name || 'Product'}
                    </Text>
                    <Text style={styles.harvestItemFarm} numberOfLines={1}>
                      {item.farm_name || 'Farm'}
                    </Text>
                    <Text style={styles.harvestQuantity}>
                      {item.quantity || 0} units
                    </Text>
                  </View>
                </View>
              );
            })}
          </ScrollView>
        ) : (
          <View style={styles.emptyState}>
            <Ionicons name="calendar-outline" size={48} color="#ccc" />
            <Text style={styles.emptyText}>No harvest planned for this week</Text>
          </View>
        )}

        <View style={styles.quickActions}>
          <TouchableOpacity style={styles.actionCard} onPress={() => router.push('/(tabs)/shop')}>
            <View style={styles.actionIcon}>
              <Ionicons name="cart" size={28} color="#4CAF50" />
            </View>
            <Text style={styles.actionText}>Shop Now</Text>
          </TouchableOpacity>
          <TouchableOpacity style={styles.actionCard} onPress={() => router.push('/(tabs)/browse')}>
            <View style={styles.actionIcon}>
              <Ionicons name="apps" size={28} color="#FF9800" />
            </View>
            <Text style={styles.actionText}>View Plans</Text>
          </TouchableOpacity>
          <TouchableOpacity style={styles.actionCard} onPress={() => router.push('/(tabs)/orders')}>
            <View style={styles.actionIcon}>
              <Ionicons name="receipt" size={28} color="#2196F3" />
            </View>
            <Text style={styles.actionText}>Orders</Text>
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
  container: { flex: 1, backgroundColor: '#f5f5f5' },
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
  greeting: { fontSize: 14, color: '#666' },
  userName: { fontSize: 20, fontWeight: 'bold', color: '#333' },
  notificationButton: { padding: 8 },
  scrollContent: { padding: 16 },
  subscriptionCard: {
    backgroundColor: '#E8F5E9',
    borderRadius: 12,
    padding: 16,
    marginBottom: 16,
  },
  cardHeader: { flexDirection: 'row', alignItems: 'center', marginBottom: 12 },
  cardTitle: { fontSize: 18, fontWeight: '600', color: '#2E7D32', marginLeft: 8 },
  subscriptionStatus: { fontSize: 14, color: '#666', marginBottom: 4 },
  nextDelivery: { fontSize: 14, color: '#666', marginBottom: 12 },
  manageButton: {
    backgroundColor: '#4CAF50',
    paddingVertical: 10,
    paddingHorizontal: 16,
    borderRadius: 8,
    alignSelf: 'flex-start',
  },
  manageButtonText: { color: '#fff', fontSize: 14, fontWeight: '600' },
  noSubscriptionCard: {
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 24,
    alignItems: 'center',
    marginBottom: 16,
  },
  noSubscriptionText: { fontSize: 16, color: '#666', marginTop: 12, marginBottom: 16 },
  subscribeButton: {
    backgroundColor: '#4CAF50',
    paddingHorizontal: 24,
    paddingVertical: 12,
    borderRadius: 8,
  },
  subscribeButtonText: { color: '#fff', fontSize: 14, fontWeight: '600' },
  sectionHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 16,
  },
  sectionTitle: { fontSize: 20, fontWeight: '600', color: '#333' },
  harvestScroll: { marginBottom: 24 },
  harvestCard: {
    width: 160,
    backgroundColor: '#fff',
    borderRadius: 12,
    marginRight: 12,
    overflow: 'hidden',
    elevation: 2,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
  },
  harvestImage: { width: '100%', height: 120, resizeMode: 'cover' },
  harvestIconPlaceholder: {
    width: '100%',
    height: 120,
    backgroundColor: '#E8F5E9',
    alignItems: 'center',
    justifyContent: 'center',
  },
  harvestInfo: { padding: 12 },
  harvestItemName: { fontSize: 14, fontWeight: '600', color: '#333', marginBottom: 4 },
  harvestItemFarm: { fontSize: 12, color: '#999', marginBottom: 4 },
  harvestQuantity: { fontSize: 12, color: '#4CAF50', fontWeight: '600' },
  emptyState: {
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 32,
    alignItems: 'center',
    marginBottom: 24,
  },
  emptyText: { fontSize: 14, color: '#999', marginTop: 12 },
  quickActions: { flexDirection: 'row', gap: 12, marginBottom: 24 },
  actionCard: {
    flex: 1,
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 16,
    alignItems: 'center',
    elevation: 2,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
  },
  actionIcon: {
    width: 56,
    height: 56,
    borderRadius: 28,
    backgroundColor: '#f5f5f5',
    alignItems: 'center',
    justifyContent: 'center',
    marginBottom: 8,
  },
  actionText: { fontSize: 12, fontWeight: '600', color: '#333', textAlign: 'center' },
  farmStory: { backgroundColor: '#fff', borderRadius: 12, padding: 16 },
  farmStoryTitle: { fontSize: 18, fontWeight: '600', color: '#333', marginBottom: 16 },
  storyItem: { flexDirection: 'row', alignItems: 'center', marginBottom: 12 },
  storyText: { fontSize: 14, color: '#666', marginLeft: 12 },
});
