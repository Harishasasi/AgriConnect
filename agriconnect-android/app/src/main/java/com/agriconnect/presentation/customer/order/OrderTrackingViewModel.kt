package com.agriconnect.presentation.customer.order

import androidx.lifecycle.SavedStateHandle
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.agriconnect.data.remote.ApiService
import com.agriconnect.data.remote.dto.OrderDto
import com.agriconnect.presentation.farmer.dashboard.UiState
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class OrderTrackingViewModel @Inject constructor(
    private val apiService: ApiService,
    savedStateHandle: SavedStateHandle
) : ViewModel() {

    private val orderId: String = checkNotNull(savedStateHandle["orderId"])

    private val _orderState = MutableStateFlow<UiState<OrderDto>>(UiState.Idle)
    val orderState: StateFlow<UiState<OrderDto>> = _orderState.asStateFlow()

    init {
        startPolling()
    }

    private fun startPolling() {
        viewModelScope.launch {
            while (isActive) {
                fetchOrderDetails()
                delay(10000) // Poll every 10 seconds
            }
        }
    }

    private suspend fun fetchOrderDetails() {
        if (_orderState.value is UiState.Idle) _orderState.value = UiState.Loading
        try {
            val response = apiService.getOrder(orderId)
            if (response.isSuccessful && response.body() != null) {
                _orderState.value = UiState.Success(response.body()!!)
            } else {
                _orderState.value = UiState.Error("Failed to fetch tracking data")
            }
        } catch (e: Exception) {
            _orderState.value = UiState.Error(e.message ?: "An error occurred")
        }
    }
}
