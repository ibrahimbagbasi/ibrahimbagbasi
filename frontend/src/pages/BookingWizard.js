import React, { useState, useEffect } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { toast } from 'sonner';
import { Calendar as CalendarIcon, Clock, User, CreditCard, Check } from 'lucide-react';
import api from '../api';

export default function BookingWizard() {
  const navigate = useNavigate();
  const { user } = useAuth();
  const [searchParams] = useSearchParams();
  const [step, setStep] = useState(1);
  const [loading, setLoading] = useState(false);

  const [services, setServices] = useState([]);
  const [staff, setStaff] = useState([]);
  const [slots, setSlots] = useState([]);

  const [booking, setBooking] = useState({
    serviceId: searchParams.get('service') || '',
    staffId: '',
    date: '',
    time: '',
    couponCode: '',
    loyaltyPoints: 0,
    noteCustomer: '',
  });

  useEffect(() => {
    if (!user) {
      navigate('/auth');
      return;
    }
    fetchServices();
  }, [user]);

  useEffect(() => {
    if (booking.serviceId) {
      fetchStaff();
    }
  }, [booking.serviceId]);

  useEffect(() => {
    if (booking.serviceId && booking.date) {
      fetchSlots();
    }
  }, [booking.serviceId, booking.date, booking.staffId]);

  const fetchServices = async () => {
    try {
      const response = await api.get('/services');
      setServices(response.data);
    } catch (error) {
      toast.error('Failed to load services');
    }
  };

  const fetchStaff = async () => {
    try {
      const response = await api.get('/staff');
      const service = services.find(s => s.id === booking.serviceId);
      const filtered = response.data.filter(s => 
        !service || s.specialties.includes(booking.serviceId)
      );
      setStaff(filtered);
    } catch (error) {
      toast.error('Failed to load staff');
    }
  };

  const fetchSlots = async () => {
    try {
      const params = {
        date: booking.date,
        serviceId: booking.serviceId,
      };
      if (booking.staffId) {
        params.staffId = booking.staffId;
      }
      const response = await api.get('/availability', { params });
      setSlots(response.data.slots || []);
    } catch (error) {
      toast.error('Failed to load available slots');
    }
  };

  const handleSubmit = async () => {
    if (!booking.serviceId || !booking.date || !booking.time) {
      toast.error('Please complete all required fields');
      return;
    }

    setLoading(true);
    try {
      const startDateTime = new Date(`${booking.date}T${booking.time}:00`);
      
      const appointmentData = {
        serviceId: booking.serviceId,
        staffId: booking.staffId || null,
        startDateTime: startDateTime.toISOString(),
        noteCustomer: booking.noteCustomer,
        couponCode: booking.couponCode || null,
        loyaltyPointsUsed: parseInt(booking.loyaltyPoints) || 0,
      };

      const response = await api.post('/appointments', appointmentData);
      
      if (response.data.requiresPayment) {
        // Redirect to payment
        const baseUrl = window.location.origin;
        const paymentResponse = await api.post('/payments/create-intent', {
          appointmentId: response.data.appointmentId,
        }, {
          headers: {
            'X-Base-URL': baseUrl,
          }
        });
        
        window.location.href = paymentResponse.data.url;
      } else {
        toast.success('Appointment booked successfully!');
        navigate('/dashboard');
      }
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Booking failed');
    } finally {
      setLoading(false);
    }
  };

  const selectedService = services.find(s => s.id === booking.serviceId);
  const selectedStaff = staff.find(s => s.id === booking.staffId);

  return (
    <div className="min-h-screen bg-background py-12 px-6">
      <div className="max-w-4xl mx-auto">
        <div className="mb-12">
          <h1 className="text-5xl font-heading font-light tracking-tight mb-4">Book Appointment</h1>
          <div className="flex gap-4 mt-8">
            {[1, 2, 3, 4].map((s) => (
              <div
                key={s}
                className={`h-2 flex-1 rounded-full transition-colors ${
                  s <= step ? 'bg-accent' : 'bg-muted'
                }`}
                data-testid={`step-indicator-${s}`}
              />
            ))}
          </div>
        </div>

        {/* Step 1: Select Service */}
        {step === 1 && (
          <div data-testid="step-service">
            <h2 className="text-3xl font-heading font-normal mb-6">Select a Service</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {services.map((service) => (
                <button
                  key={service.id}
                  onClick={() => {
                    setBooking({ ...booking, serviceId: service.id });
                    setStep(2);
                  }}
                  className={`text-left p-6 border rounded-sm transition-all ${
                    booking.serviceId === service.id
                      ? 'border-accent bg-accent/5'
                      : 'border-border hover:border-accent/50'
                  }`}
                  data-testid={`select-service-${service.id}`}
                >
                  <h3 className="text-xl font-heading mb-2">{service.name}</h3>
                  <p className="text-sm text-muted-foreground mb-2">{service.description}</p>
                  <div className="flex gap-4 text-sm">
                    <span>{service.durationMin} min</span>
                    <span className="text-accent font-medium">${service.price}</span>
                  </div>
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Step 2: Select Staff */}
        {step === 2 && (
          <div data-testid="step-staff">
            <h2 className="text-3xl font-heading font-normal mb-6">Choose Your Stylist</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <button
                onClick={() => {
                  setBooking({ ...booking, staffId: '' });
                  setStep(3);
                }}
                className="text-left p-6 border border-border hover:border-accent/50 rounded-sm"
                data-testid="select-staff-any"
              >
                <h3 className="text-xl font-heading mb-2">No Preference</h3>
                <p className="text-sm text-muted-foreground">We'll assign the earliest available stylist</p>
              </button>
              {staff.map((s) => (
                <button
                  key={s.id}
                  onClick={() => {
                    setBooking({ ...booking, staffId: s.id });
                    setStep(3);
                  }}
                  className={`text-left p-6 border rounded-sm transition-all ${
                    booking.staffId === s.id
                      ? 'border-accent bg-accent/5'
                      : 'border-border hover:border-accent/50'
                  }`}
                  data-testid={`select-staff-${s.id}`}
                >
                  <User className="w-8 h-8 mb-3 text-accent" strokeWidth={1.5} />
                  <h3 className="text-xl font-heading mb-2">{s.displayName}</h3>
                </button>
              ))}
            </div>
            <Button
              onClick={() => setStep(1)}
              variant="outline"
              className="mt-6"
              data-testid="back-to-service"
            >
              Back
            </Button>
          </div>
        )}

        {/* Step 3: Select Date & Time */}
        {step === 3 && (
          <div data-testid="step-datetime">
            <h2 className="text-3xl font-heading font-normal mb-6">Choose Date & Time</h2>
            <div className="space-y-6">
              <div>
                <Label htmlFor="date">Date</Label>
                <Input
                  id="date"
                  type="date"
                  value={booking.date}
                  onChange={(e) => setBooking({ ...booking, date: e.target.value })}
                  min={new Date().toISOString().split('T')[0]}
                  className="h-12"
                  data-testid="date-input"
                />
              </div>
              {booking.date && (
                <div>
                  <Label>Available Times</Label>
                  <div className="grid grid-cols-4 md:grid-cols-6 gap-2 mt-2">
                    {slots.length === 0 ? (
                      <p className="col-span-full text-muted-foreground">No slots available</p>
                    ) : (
                      slots.map((slot) => (
                        <button
                          key={slot}
                          onClick={() => {
                            setBooking({ ...booking, time: slot });
                            setStep(4);
                          }}
                          className={`p-3 border rounded-sm text-sm transition-all ${
                            booking.time === slot
                              ? 'border-accent bg-accent text-white'
                              : 'border-border hover:border-accent/50'
                          }`}
                          data-testid={`select-time-${slot}`}
                        >
                          {slot}
                        </button>
                      ))
                    )}
                  </div>
                </div>
              )}
            </div>
            <Button
              onClick={() => setStep(2)}
              variant="outline"
              className="mt-6"
              data-testid="back-to-staff"
            >
              Back
            </Button>
          </div>
        )}

        {/* Step 4: Summary & Payment */}
        {step === 4 && (
          <div data-testid="step-summary">
            <h2 className="text-3xl font-heading font-normal mb-6">Confirm & Pay</h2>
            
            <div className="bg-white border border-border p-8 rounded-sm mb-6">
              <h3 className="text-xl font-heading mb-4">Appointment Summary</h3>
              <div className="space-y-3 text-sm">
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Service:</span>
                  <span className="font-medium">{selectedService?.name}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Stylist:</span>
                  <span className="font-medium">{selectedStaff?.displayName || 'Any available'}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Date & Time:</span>
                  <span className="font-medium">{booking.date} at {booking.time}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Duration:</span>
                  <span className="font-medium">{selectedService?.durationMin} minutes</span>
                </div>
                <div className="flex justify-between pt-3 border-t border-border">
                  <span className="font-medium">Total:</span>
                  <span className="text-xl font-heading text-accent">${selectedService?.price}</span>
                </div>
              </div>
            </div>

            <div className="space-y-4">
              <div>
                <Label htmlFor="coupon">Coupon Code (optional)</Label>
                <Input
                  id="coupon"
                  value={booking.couponCode}
                  onChange={(e) => setBooking({ ...booking, couponCode: e.target.value })}
                  placeholder="Enter coupon code"
                  className="h-12"
                  data-testid="coupon-input"
                />
              </div>
              <div>
                <Label htmlFor="note">Note (optional)</Label>
                <Input
                  id="note"
                  value={booking.noteCustomer}
                  onChange={(e) => setBooking({ ...booking, noteCustomer: e.target.value })}
                  placeholder="Any special requests?"
                  className="h-12"
                  data-testid="note-input"
                />
              </div>
            </div>

            <div className="flex gap-4 mt-8">
              <Button
                onClick={() => setStep(3)}
                variant="outline"
                className="flex-1"
                data-testid="back-to-datetime"
              >
                Back
              </Button>
              <Button
                onClick={handleSubmit}
                disabled={loading}
                className="flex-1 bg-accent text-white hover:bg-accent/90 h-12 rounded-full text-sm uppercase tracking-widest"
                data-testid="confirm-booking-btn"
              >
                {loading ? 'Processing...' : 'Confirm & Pay'}
              </Button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
