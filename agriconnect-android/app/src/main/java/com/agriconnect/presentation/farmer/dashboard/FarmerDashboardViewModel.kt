package com.agriconnect.presentation.farmer.dashboard

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.agriconnect.data.remote.ApiService
import com.agriconnect.data.remote.dto.DashboardStatsDto
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import javax.inject.Inject

sealed class UiState<out T> {
    object Idle : UiState<Nothing>()
    object Loading : UiState<Nothing>()
    data class Success<T>(val data: T) : UiState<T>()
    data class Error(val message: String) : UiState<Nothing>()
}

@HiltViewModel
class FarmerDashboardViewModel @Inject constructor(
    private val apiService: ApiService
) : ViewModel() {

    private val _dashboardState = MutableStateFlow<UiState<DashboardStatsDto>>(UiState.Idle)
    val dashboardState: StateFlow<UiState<DashboardStatsDto>> = _dashboardState.asStateFlow()

    init {
        loadDashboard()
    }

    fun loadDashboard() {
        viewModelScope.launch {
            _dashboardState.value = UiState.Loading
            try {
                val response = apiService.getFarmerDashboard()
                if (response.isSuccessful && response.body() != null) {
                    _dashboardState.value = UiState.Success(response.body()!!)
                } else {
                    _dashboardState.value = UiState.Error(response.errorBody()?.string() ?: "Failed to load dashboard")
                }
            } catch (e: Exception) {
                _dashboardState.value = UiState.Error(e.message ?: "An error occurred")
            }
        }
    }
}
