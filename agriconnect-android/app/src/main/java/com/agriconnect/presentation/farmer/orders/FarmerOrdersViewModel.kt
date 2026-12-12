package com.agriconnect.presentation.farmer.orders

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.agriconnect.data.remote.ApiService
import com.agriconnect.data.remote.dto.FarmerOrderDto
import com.agriconnect.data.remote.dto.FarmerOrderUpdateStatusDto
import com.agriconnect.presentation.farmer.dashboard.UiState
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class FarmerOrdersViewModel @Inject constructor(
    private val apiService: ApiService
) : ViewModel() {

    private val _ordersState = MutableStateFlow<UiState<List<FarmerOrderDto>>>(UiState.Idle)
    val ordersState: StateFlow<UiState<List<FarmerOrderDto>>> = _ordersState.asStateFlow()

    fun fetchOrders(status: String = "all") {
        viewModelScope.launch {
            _ordersState.value = UiState.Loading
            try {
                val response = apiService.getFarmerOrders(status = status)
                if (response.isSuccessful && response.body() != null) {
                    _ordersState.value = UiState.Success(response.body()!!)
                } else {
                    _ordersState.value = UiState.Error("Failed to fetch orders")
                }
            } catch (e: Exception) {
                _ordersState.value = UiState.Error(e.message ?: "An error occurred")
            }
        }
    }

    fun updateOrderStatus(orderItemId: String, newStatus: String) {
        viewModelScope.launch {
            try {
                val response = apiService.updateOrderStatus(orderItemId, FarmerOrderUpdateStatusDto(newStatus))
                if (response.isSuccessful) {
                    fetchOrders() // Refresh list
                }
            } catch (e: Exception) {
                // handle error
            }
        }
    }
}
