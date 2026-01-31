import React, { createContext, useContext, useState } from 'react';

const BookingContext = createContext();

export const BookingProvider = ({ children }) => {
  const [bookingData, setBookingData] = useState({
    service: null,
    staff: null,
    date: null,
    time: null,
    coupon: null,
    loyaltyPoints: 0,
  });
  const [currentStep, setCurrentStep] = useState(1);

  const updateBooking = (data) => {
    setBookingData((prev) => ({ ...prev, ...data }));
  };

  const resetBooking = () => {
    setBookingData({
      service: null,
      staff: null,
      date: null,
      time: null,
      coupon: null,
      loyaltyPoints: 0,
    });
    setCurrentStep(1);
  };

  const nextStep = () => setCurrentStep((prev) => Math.min(prev + 1, 5));
  const prevStep = () => setCurrentStep((prev) => Math.max(prev - 1, 1));

  return (
    <BookingContext.Provider
      value={{
        bookingData,
        updateBooking,
        resetBooking,
        currentStep,
        setCurrentStep,
        nextStep,
        prevStep,
      }}
    >
      {children}
    </BookingContext.Provider>
  );
};

export const useBooking = () => {
  const context = useContext(BookingContext);
  if (!context) {
    throw new Error('useBooking must be used within BookingProvider');
  }
  return context;
};
