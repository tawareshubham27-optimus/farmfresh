import React, { useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  SafeAreaView,
  TextInput,
  Alert,
} from 'react-native';
import { useRouter, useLocalSearchParams } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import { useAuthStore } from '../store/authStore';
import axios from 'axios';

const API_URL = process.env.EXPO_PUBLIC_BACKEND_URL;

const WEEKDAYS = [
  { id: 1, name: 'Monday', short: 'Mon' },
  { id: 2, name: 'Tuesday', short: 'Tue' },
  { id: 3, name: 'Wednesday', short: 'Wed' },
  { id: 4, name: 'Thursday', short: 'Thu' },
  { id: 5, name: 'Friday', short: 'Fri' },
  { id: 6, name: 'Saturday', short: 'Sat' },
  { id: 0, name: 'Sunday', short: 'Sun' },
];

const PAYMENT_METHODS = [
  { id: 'upi', name: 'UPI', icon: 'phone-portrait' },
  { id: 'card', name: 'Credit/Debit Card', icon: 'card' },
  { id: 'netbanking', name: 'Net Banking', icon: 'globe' },
  { id: 'cod', name: 'Cash on Delivery', icon: 'cash' },
];

export default function CheckoutScreen() {
  const router = useRouter();
  const user = useAuthStore((state) => state.user);
  const sessionToken = useAuthStore((state) => state.sessionToken);
  const [selectedDay, setSelectedDay] = useState<number>(1);
  const [paymentMethod, setPaymentMethod] = useState('upi');
  const [address, setAddress] = useState(user?.address || '');
  const [phone, setPhone] = useState(user?.phone || '');
  const [loading, setLoading] = useState(false);

  // Mock cart data - in real app, this would come from cart state
  const cartItems = [
    { name: 'Fresh Tomatoes', quantity: 2, price: 40, unit: 'kg' },
    { name: 'Fresh Apples', quantity: 1, price: 120, unit: 'kg' },
    { name: 'Farm Fresh Eggs', quantity: 1, price: 90, unit: 'dozen' },
  ];

  const subtotal = cartItems.reduce((sum, item) => sum + (item.price * item.quantity), 0);
  const deliveryFee = 30;
  const total = subtotal + deliveryFee;

  const handlePlaceOrder = async () => {
    if (!address.trim()) {
      Alert.alert('Error', 'Please enter delivery address');
      return;
    }
    if (!phone.trim()) {
      Alert.alert('Error', 'Please enter phone number');
      return;
    }

    try {
      setLoading(true);
      
      // Calculate delivery date (next occurrence of selected day)
      const today = new Date();
      const daysUntilDelivery = (selectedDay - today.getDay() + 7) % 7 || 7;
      const deliveryDate = new Date(today);
      deliveryDate.setDate(today.getDate() + daysUntilDelivery);

      // Create order
      const orderData = {
        items: cartItems.map(item => ({
          product_id: `prod_${Math.random().toString(36).substr(2, 9)}`,
          name: item.name,
          quantity: item.quantity,
          price: item.price,
          unit: item.unit,
        })),
        addons: [],
        delivery_date: deliveryDate.toISOString(),
        delivery_address: address,
        phone: phone,
        payment_method: paymentMethod,
      };

      await axios.post(`${API_URL}/api/orders`, orderData, {
        headers: { Authorization: `Bearer ${sessionToken}` },
      });

      // Simulate payment processing
      setTimeout(() => {
        setLoading(false);
        router.replace('/order-success');
      }, 2000);
    } catch (error: any) {
      console.error('Order error:', error);
      setLoading(false);
      Alert.alert('Error', error.response?.data?.detail || 'Failed to place order');
    }
  };

  return (
    <SafeAreaView style={styles.container}>
      <View style={styles.header}>
        <TouchableOpacity onPress={() => router.back()} style={styles.backButton}>
          <Ionicons name="arrow-back" size={24} color="#333" />
        </TouchableOpacity>
        <Text style={styles.headerTitle}>Checkout</Text>
        <View style={{ width: 24 }} />
      </View>

      <ScrollView contentContainerStyle={styles.content}>
        {/* Delivery Address */}
        <View style={styles.section}>
          <View style={styles.sectionHeader}>
            <Ionicons name="location" size={24} color="#4CAF50" />
            <Text style={styles.sectionTitle}>Delivery Address</Text>
          </View>
          <TextInput
            style={styles.input}
            placeholder="Enter your complete address"
            value={address}
            onChangeText={setAddress}
            multiline
            numberOfLines={3}
          />
          <TextInput
            style={styles.input}
            placeholder="Phone Number"
            value={phone}
            onChangeText={setPhone}
            keyboardType="phone-pad"
          />
        </View>

        {/* Delivery Day Selection */}
        <View style={styles.section}>
          <View style={styles.sectionHeader}>
            <Ionicons name="calendar" size={24} color="#4CAF50" />
            <Text style={styles.sectionTitle}>Select Delivery Day</Text>
          </View>
          <Text style={styles.sectionSubtitle}>Choose your preferred weekly delivery day</Text>
          <View style={styles.daysGrid}>
            {WEEKDAYS.map(day => (
              <TouchableOpacity
                key={day.id}
                style={[
                  styles.dayChip,
                  selectedDay === day.id && styles.dayChipActive,
                ]}
                onPress={() => setSelectedDay(day.id)}
              >
                <Text style={[
                  styles.dayText,
                  selectedDay === day.id && styles.dayTextActive,
                ]}>
                  {day.short}
                </Text>
              </TouchableOpacity>
            ))}
          </View>
        </View>

        {/* Payment Method */}
        <View style={styles.section}>
          <View style={styles.sectionHeader}>
            <Ionicons name="wallet" size={24} color="#4CAF50" />
            <Text style={styles.sectionTitle}>Payment Method</Text>
          </View>
          {PAYMENT_METHODS.map(method => (
            <TouchableOpacity
              key={method.id}
              style={[
                styles.paymentOption,
                paymentMethod === method.id && styles.paymentOptionActive,
              ]}
              onPress={() => setPaymentMethod(method.id)}
            >
              <View style={styles.paymentLeft}>
                <View style={[
                  styles.paymentIcon,
                  paymentMethod === method.id && styles.paymentIconActive,
                ]}>
                  <Ionicons 
                    name={method.icon as any} 
                    size={24} 
                    color={paymentMethod === method.id ? '#4CAF50' : '#666'} 
                  />
                </View>
                <Text style={[
                  styles.paymentText,
                  paymentMethod === method.id && styles.paymentTextActive,
                ]}>
                  {method.name}
                </Text>
              </View>
              <Ionicons 
                name={paymentMethod === method.id ? 'radio-button-on' : 'radio-button-off'} 
                size={24} 
                color={paymentMethod === method.id ? '#4CAF50' : '#ccc'} 
              />
            </TouchableOpacity>
          ))}
        </View>

        {/* Order Summary */}
        <View style={styles.section}>
          <View style={styles.sectionHeader}>
            <Ionicons name="receipt" size={24} color="#4CAF50" />
            <Text style={styles.sectionTitle}>Order Summary</Text>
          </View>
          {cartItems.map((item, index) => (
            <View key={index} style={styles.orderItem}>
              <Text style={styles.orderItemName}>
                {item.name} ({item.quantity} {item.unit})
              </Text>
              <Text style={styles.orderItemPrice}>₹{item.price * item.quantity}</Text>
            </View>
          ))}
          <View style={styles.divider} />
          <View style={styles.orderItem}>
            <Text style={styles.orderItemName}>Subtotal</Text>
            <Text style={styles.orderItemPrice}>₹{subtotal}</Text>
          </View>
          <View style={styles.orderItem}>
            <Text style={styles.orderItemName}>Delivery Fee</Text>
            <Text style={styles.orderItemPrice}>₹{deliveryFee}</Text>
          </View>
          <View style={styles.divider} />
          <View style={styles.orderItem}>
            <Text style={styles.totalLabel}>Total Amount</Text>
            <Text style={styles.totalAmount}>₹{total}</Text>
          </View>
        </View>
      </ScrollView>

      <View style={styles.footer}>
        <View style={styles.footerTotal}>
          <Text style={styles.footerLabel}>Total to Pay</Text>
          <Text style={styles.footerAmount}>₹{total}</Text>
        </View>
        <TouchableOpacity
          style={[styles.placeOrderButton, loading && styles.buttonDisabled]}
          onPress={handlePlaceOrder}
          disabled={loading}
        >
          {loading ? (
            <Text style={styles.placeOrderButtonText}>Processing...</Text>
          ) : (
            <>
              <Text style={styles.placeOrderButtonText}>Place Order</Text>
              <Ionicons name="arrow-forward" size={20} color="#fff" />
            </>
          )}
        </TouchableOpacity>
      </View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#f5f5f5' },
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingHorizontal: 16,
    paddingVertical: 16,
    backgroundColor: '#fff',
    borderBottomWidth: 1,
    borderBottomColor: '#f0f0f0',
  },
  backButton: { padding: 4 },
  headerTitle: { fontSize: 20, fontWeight: 'bold', color: '#333' },
  content: { padding: 16, paddingBottom: 100 },
  section: {
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 16,
    marginBottom: 16,
  },
  sectionHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 12,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: '600',
    color: '#333',
    marginLeft: 8,
  },
  sectionSubtitle: {
    fontSize: 14,
    color: '#666',
    marginBottom: 12,
  },
  input: {
    borderWidth: 1,
    borderColor: '#ddd',
    borderRadius: 8,
    padding: 12,
    fontSize: 14,
    color: '#333',
    marginBottom: 12,
  },
  daysGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
  },
  dayChip: {
    paddingHorizontal: 16,
    paddingVertical: 10,
    borderRadius: 8,
    backgroundColor: '#f5f5f5',
    borderWidth: 2,
    borderColor: '#f5f5f5',
  },
  dayChipActive: {
    backgroundColor: '#E8F5E9',
    borderColor: '#4CAF50',
  },
  dayText: {
    fontSize: 14,
    fontWeight: '600',
    color: '#666',
  },
  dayTextActive: { color: '#4CAF50' },
  paymentOption: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    padding: 12,
    borderRadius: 8,
    backgroundColor: '#f9f9f9',
    marginBottom: 8,
    borderWidth: 2,
    borderColor: '#f9f9f9',
  },
  paymentOptionActive: {
    backgroundColor: '#E8F5E9',
    borderColor: '#4CAF50',
  },
  paymentLeft: { flexDirection: 'row', alignItems: 'center' },
  paymentIcon: {
    width: 48,
    height: 48,
    borderRadius: 24,
    backgroundColor: '#fff',
    alignItems: 'center',
    justifyContent: 'center',
    marginRight: 12,
  },
  paymentIconActive: { backgroundColor: '#fff' },
  paymentText: { fontSize: 14, fontWeight: '500', color: '#666' },
  paymentTextActive: { color: '#4CAF50', fontWeight: '600' },
  orderItem: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: 8,
  },
  orderItemName: { fontSize: 14, color: '#666' },
  orderItemPrice: { fontSize: 14, fontWeight: '600', color: '#333' },
  divider: {
    height: 1,
    backgroundColor: '#f0f0f0',
    marginVertical: 12,
  },
  totalLabel: { fontSize: 16, fontWeight: '600', color: '#333' },
  totalAmount: { fontSize: 18, fontWeight: 'bold', color: '#4CAF50' },
  footer: {
    position: 'absolute',
    bottom: 0,
    left: 0,
    right: 0,
    backgroundColor: '#fff',
    padding: 16,
    borderTopWidth: 1,
    borderTopColor: '#f0f0f0',
  },
  footerTotal: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: 12,
  },
  footerLabel: { fontSize: 14, color: '#666' },
  footerAmount: { fontSize: 20, fontWeight: 'bold', color: '#333' },
  placeOrderButton: {
    backgroundColor: '#4CAF50',
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 16,
    borderRadius: 12,
  },
  placeOrderButtonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
    marginRight: 8,
  },
  buttonDisabled: { opacity: 0.6 },
});
