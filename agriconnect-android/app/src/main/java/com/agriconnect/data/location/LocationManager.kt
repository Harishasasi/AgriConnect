package com.agriconnect.data.location

import android.annotation.SuppressLint
import android.content.Context
import com.google.android.gms.location.CurrentLocationRequest
import com.google.android.gms.location.LocationCallback
import com.google.android.gms.location.LocationRequest
import com.google.android.gms.location.LocationServices
import com.google.android.gms.location.Priority
import dagger.hilt.android.qualifiers.ApplicationContext
import kotlinx.coroutines.suspendCancellableCoroutine
import javax.inject.Inject
import kotlin.coroutines.resume

data class LatLng(val latitude: Double, val longitude: Double)

class LocationManager @Inject constructor(
    @ApplicationContext private val context: Context
) {
    private val fusedClient = LocationServices.getFusedLocationProviderClient(context)
    
    @SuppressLint("MissingPermission") // Caller must check permissions
    suspend fun getCurrentLocation(): LatLng? {
        return suspendCancellableCoroutine { cont ->
            val request = CurrentLocationRequest.Builder()
                .setPriority(Priority.PRIORITY_HIGH_ACCURACY)
                .build()
                
            fusedClient.getCurrentLocation(request, null)
                .addOnSuccessListener { loc ->
                    if (loc != null) {
                        cont.resume(LatLng(loc.latitude, loc.longitude))
                    } else {
                        cont.resume(null)
                    }
                }
                .addOnFailureListener {
                    cont.resume(null)
                }
                .addOnCanceledListener {
                    cont.resume(null)
                }
        }
    }
    
    @SuppressLint("MissingPermission") // Caller must check permissions
    fun startLocationUpdates(callback: (LatLng) -> Unit): LocationCallback {
        val request = LocationRequest.Builder(Priority.PRIORITY_HIGH_ACCURACY, 5000)
            .setMinUpdateIntervalMillis(2000)
            .build()
            
        val locationCallback = object : LocationCallback() {
            override fun onLocationResult(result: com.google.android.gms.location.LocationResult) {
                result.lastLocation?.let {
                    callback(LatLng(it.latitude, it.longitude))
                }
            }
        }
        
        fusedClient.requestLocationUpdates(request, locationCallback, android.os.Looper.getMainLooper())
        return locationCallback
    }
    
    fun stopLocationUpdates(callback: LocationCallback) {
        fusedClient.removeLocationUpdates(callback)
    }
}
