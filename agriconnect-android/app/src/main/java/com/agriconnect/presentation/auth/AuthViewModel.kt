package com.agriconnect.presentation.auth

import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.Preferences
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.agriconnect.data.remote.ApiService
import com.agriconnect.data.remote.dto.*
import com.agriconnect.di.DataStoreKeys
import androidx.datastore.preferences.core.edit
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
class AuthViewModel @Inject constructor(
    private val apiService: ApiService,
    private val dataStore: DataStore<Preferences>
) : ViewModel() {

    private val _loginState = MutableStateFlow<UiState<TokenResponse>>(UiState.Idle)
    val loginState: StateFlow<UiState<TokenResponse>> = _loginState.asStateFlow()

    private val _registerState = MutableStateFlow<UiState<RegisterResponse>>(UiState.Idle)
    val registerState: StateFlow<UiState<RegisterResponse>> = _registerState.asStateFlow()

    private val _otpState = MutableStateFlow<UiState<TokenResponse>>(UiState.Idle)
    val otpState: StateFlow<UiState<TokenResponse>> = _otpState.asStateFlow()

    fun login(identifier: String, password: String, role: String) {
        viewModelScope.launch {
            _loginState.value = UiState.Loading
            try {
                val response = apiService.login(LoginRequest(identifier, password, role))
                if (response.isSuccessful && response.body() != null) {
                    val tokenResponse = response.body()!!
                    saveToken(tokenResponse.access_token, tokenResponse.user.role, tokenResponse.user.id, tokenResponse.user.name)
                    _loginState.value = UiState.Success(tokenResponse)
                } else {
                    _loginState.value = UiState.Error(response.errorBody()?.string() ?: "Login failed")
                }
            } catch (e: Exception) {
                _loginState.value = UiState.Error(e.message ?: "An error occurred")
            }
        }
    }

    fun registerFarmer(request: FarmerRegisterRequest) {
        viewModelScope.launch {
            _registerState.value = UiState.Loading
            try {
                val response = apiService.registerFarmer(request)
                if (response.isSuccessful && response.body() != null) {
                    _registerState.value = UiState.Success(response.body()!!)
                } else {
                    _registerState.value = UiState.Error(response.errorBody()?.string() ?: "Registration failed")
                }
            } catch (e: Exception) {
                _registerState.value = UiState.Error(e.message ?: "An error occurred")
            }
        }
    }

    fun registerCustomer(request: CustomerRegisterRequest) {
        viewModelScope.launch {
            _registerState.value = UiState.Loading
            try {
                val response = apiService.registerCustomer(request)
                if (response.isSuccessful && response.body() != null) {
                    _registerState.value = UiState.Success(response.body()!!)
                } else {
                    _registerState.value = UiState.Error(response.errorBody()?.string() ?: "Registration failed")
                }
            } catch (e: Exception) {
                _registerState.value = UiState.Error(e.message ?: "An error occurred")
            }
        }
    }

    fun verifyOtp(userId: String, userType: String, otp: String) {
        viewModelScope.launch {
            _otpState.value = UiState.Loading
            try {
                val response = apiService.verifyOtp(OTPVerifyRequest(userId, userType, otp))
                if (response.isSuccessful && response.body() != null) {
                    val tokenResponse = response.body()!!
                    saveToken(tokenResponse.access_token, tokenResponse.user.role, tokenResponse.user.id, tokenResponse.user.name)
                    _otpState.value = UiState.Success(tokenResponse)
                } else {
                    _otpState.value = UiState.Error(response.errorBody()?.string() ?: "OTP Verification failed")
                }
            } catch (e: Exception) {
                _otpState.value = UiState.Error(e.message ?: "An error occurred")
            }
        }
    }

    fun resetState() {
        _loginState.value = UiState.Idle
        _registerState.value = UiState.Idle
        _otpState.value = UiState.Idle
    }

    private suspend fun saveToken(token: String, role: String, userId: String, userName: String) {
        dataStore.edit { preferences ->
            preferences[DataStoreKeys.ACCESS_TOKEN] = token
            preferences[DataStoreKeys.USER_ROLE] = role
            preferences[DataStoreKeys.USER_ID] = userId
            preferences[DataStoreKeys.USER_NAME] = userName
        }
    }

    fun logout() {
        viewModelScope.launch {
            dataStore.edit { preferences ->
                preferences.remove(DataStoreKeys.ACCESS_TOKEN)
                preferences.remove(DataStoreKeys.USER_ROLE)
                preferences.remove(DataStoreKeys.USER_ID)
                preferences.remove(DataStoreKeys.USER_NAME)
            }
            resetState()
        }
    }
}
