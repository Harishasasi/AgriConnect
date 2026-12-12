package com.agriconnect.presentation.customer.order

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.agriconnect.data.remote.ApiService
import com.agriconnect.data.remote.dto.OrderDto
import com.agriconnect.presentation.farmer.dashboard.UiState
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class OrderHistoryViewModel @Inject constructor(
    private val apiService: ApiService
) : ViewModel() {

    private val _historyState = MutableStateFlow<UiState<List<OrderDto>>>(UiState.Idle)
    val historyState: StateFlow<UiState<List<OrderDto>>> = _historyState.asStateFlow()

    init {
        fetchHistory()
    }

    private fun fetchHistory() {
        viewModelScope.launch {
            _historyState.value = UiState.Loading
            try {
                val response = apiService.getOrderHistory()
                if (response.isSuccessful && response.body() != null) {
                    _historyState.value = UiState.Success(response.body()!!)
                } else {
                    _historyState.value = UiState.Error("Failed to load order history")
                }
            } catch (e: Exception) {
                _historyState.value = UiState.Error(e.message ?: "An error occurred")
            }
        }
    }
}
