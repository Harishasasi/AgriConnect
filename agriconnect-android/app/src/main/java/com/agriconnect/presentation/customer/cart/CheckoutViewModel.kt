package com.agriconnect.presentation.customer.cart

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.agriconnect.data.remote.ApiService
import com.agriconnect.data.remote.dto.OrderCreateRequest
import com.agriconnect.data.remote.dto.PaymentVerifyRequest
import com.agriconnect.data.remote.dto.RazorpayOrderDto
import com.agriconnect.presentation.farmer.dashboard.UiState
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class CheckoutViewModel @Inject constructor(
    private val apiService: ApiService
) : ViewModel() {

    private val _orderState = MutableStateFlow<UiState<RazorpayOrderDto>>(UiState.Idle)
    val orderState: StateFlow<UiState<RazorpayOrderDto>> = _orderState.asStateFlow()
    
    private val _verifyState = MutableStateFlow<UiState<String>>(UiState.Idle)
    val verifyState: StateFlow<UiState<String>> = _verifyState.asStateFlow()

    fun placeOrder(address: String, notes: String?) {
        viewModelScope.launch {
            _orderState.value = UiState.Loading
            try {
                // Lat Lng mocked for stub
                val request = OrderCreateRequest(
                    deliveryAddress = address,
                    deliveryLatitude = 18.5204,
                    deliveryLongitude = 73.8567,
                    notes = notes
                )
                val response = apiService.placeOrder(request)
                if (response.isSuccessful && response.body() != null) {
                    _orderState.value = UiState.Success(response.body()!!)
                } else {
                    _orderState.value = UiState.Error("Failed to place order: " + response.message())
                }
            } catch (e: Exception) {
                _orderState.value = UiState.Error(e.message ?: "An error occurred")
            }
        }
    }

    fun verifyPayment(razorpayOrderId: String, razorpayPaymentId: String, signature: String) {
        viewModelScope.launch {
            _verifyState.value = UiState.Loading
            try {
                val req = PaymentVerifyRequest(razorpayOrderId, razorpayPaymentId, signature)
                val res = apiService.verifyPayment(req)
                if (res.isSuccessful && res.body()?.success == true) {
                    _verifyState.value = UiState.Success(res.body()!!.orderId)
                } else {
                    _verifyState.value = UiState.Error("Payment verification failed")
                }
            } catch (e: Exception) {
                _verifyState.value = UiState.Error(e.message ?: "Error verifying payment")
            }
        }
    }
}
