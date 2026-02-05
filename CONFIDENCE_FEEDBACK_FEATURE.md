# Confidence Feedback Feature Implementation

## Overview
This feature adds confidence-based feedback to the crop disease detection system, helping users understand when their uploaded images may not provide reliable disease detection results.

## Features Implemented

### 1. Confidence Threshold Configuration
- **Default Threshold**: 0.7 (70%)
- **Configurable**: Can be adjusted via API endpoints
- **Validation**: Ensures threshold is between 0.0 and 1.0

### 2. Low Confidence Detection
- **Automatic Detection**: System checks if prediction confidence is below threshold
- **Early Feedback**: Returns feedback immediately without proceeding to disease detection
- **Database Logging**: Low confidence predictions are still logged for analysis

### 3. User Feedback System
- **Clear Messaging**: Explains why image quality is insufficient
- **Confidence Display**: Shows actual confidence score and threshold
- **Retake Suggestions**: Provides specific guidance for better photos

### 4. Retake Suggestions
The system provides the following suggestions when confidence is low:
- Retake the photo from a different angle
- Ensure good lighting conditions
- Make sure the crop leaves are clearly visible
- Avoid blurry or distant shots
- Capture multiple leaves if possible

## API Endpoints

### GET /confidence-threshold
Returns the current confidence threshold.

**Response:**
```json
{
  "confidence_threshold": 0.7
}
```

### POST /confidence-threshold
Updates the confidence threshold.

**Request:**
```
threshold: 0.8 (form data)
```

**Response:**
```json
{
  "confidence_threshold": 0.8,
  "message": "Threshold updated successfully"
}
```

### POST /predict (Modified)
The existing predict endpoint now returns additional confidence-related fields.

**High Confidence Response:**
```json
{
  "crop": "tomato",
  "prediction": "Tomato Early Blight",
  "confidence": 0.85,
  "confidence_threshold": 0.7,
  "low_confidence": false,
  "probabilities": {...},
  "model_used": "cnn",
  "details": {...},
  "latency_ms": 150,
  "place_label": "City, State"
}
```

**Low Confidence Response:**
```json
{
  "crop": "tomato",
  "confidence": 0.45,
  "confidence_threshold": 0.7,
  "low_confidence": true,
  "message": "Image quality is insufficient for reliable disease detection",
  "suggestions": [
    "Retake the photo from a different angle",
    "Ensure good lighting conditions",
    "Make sure the crop leaves are clearly visible",
    "Avoid blurry or distant shots",
    "Capture multiple leaves if possible"
  ],
  "predicted_class": "Tomato Healthy",
  "probabilities": {...},
  "model_used": "cnn",
  "latency_ms": 120,
  "place_label": "City, State"
}
```

## Frontend Changes

### Analysis Page Updates
- **Low Confidence Warning Card**: Displays when confidence is below threshold
- **Confidence Metrics**: Shows actual confidence percentage and threshold
- **Retake Button**: Direct link back to main page for new photo
- **Conditional Rendering**: Disease details only shown for high confidence predictions

### UI Components
- **Yellow Warning Theme**: Uses yellow color scheme for low confidence warnings
- **Bilingual Support**: All messages available in English and Hindi
- **Responsive Design**: Works on all device sizes

## Database Schema Updates

### Predictions Collection
New fields added to prediction documents:
```json
{
  "confidence": 0.45,
  "low_confidence": true,
  // ... existing fields
}
```

## Configuration

### Environment Variables
- `CONFIDENCE_THRESHOLD`: Default confidence threshold (optional, defaults to 0.7)

### Runtime Configuration
- Threshold can be updated via API without server restart
- Changes take effect immediately for new predictions

## Testing

A comprehensive test script is provided: `test_confidence_feature.py`

**To run tests:**
```bash
cd crops
python test_confidence_feature.py
```

**Test Coverage:**
- Confidence threshold GET/POST endpoints
- Predict endpoint structure validation
- Low confidence detection
- High confidence flow
- Error handling

## Usage Examples

### Setting Custom Threshold
```bash
curl -X POST "http://localhost:8000/confidence-threshold" \
     -d "threshold=0.8"
```

### Checking Current Threshold
```bash
curl "http://localhost:8000/confidence-threshold"
```

### Testing with Low Quality Image
Upload a blurry or low-quality image to see the confidence feedback in action.

## Benefits

1. **Improved User Experience**: Users get immediate feedback on image quality
2. **Reduced False Positives**: Prevents unreliable predictions from being displayed
3. **Educational**: Helps users learn how to take better photos
4. **Transparency**: Shows confidence scores for all predictions
5. **Configurable**: Threshold can be adjusted based on requirements

## Future Enhancements

1. **Image Quality Analysis**: Additional checks for blur, lighting, etc.
2. **Dynamic Thresholds**: Different thresholds per crop type
3. **User Feedback Loop**: Allow users to rate prediction accuracy
4. **Advanced Suggestions**: AI-powered photo improvement recommendations
5. **Confidence History**: Track confidence trends over time

## Troubleshooting

### Common Issues

1. **Backend Not Running**
   ```bash
   uvicorn crops.backend.main:app --reload
   ```

2. **Frontend Build Errors**
   ```bash
   cd crops/gui
   npm run dev
   ```

3. **Confidence Always Low**
   - Check model files are present
   - Verify image preprocessing
   - Consider lowering threshold temporarily

### Debug Mode
Enable debug logging by setting environment variable:
```bash
export LOG_LEVEL=DEBUG
```

## Support

For issues or questions about this feature:
1. Check the test script output
2. Review backend logs
3. Verify frontend console for errors
4. Test with known good/bad images
