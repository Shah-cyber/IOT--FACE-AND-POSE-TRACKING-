# 🎯 Exercise Form Validation - Biomechanically Correct Angle Ranges

## 📐 **Proper Angle Thresholds for Exercise Validation**

This guide provides research-backed angle ranges for correct exercise form based on:
- Kinesiology and biomechanics research
- NASM (National Academy of Sports Medicine) guidelines
- ACE (American Council on Exercise) standards
- Physical therapy best practices

---

## 💪 **1. BICEP CURL (Dumbbell/Barbell)**

### Joint Angles to Monitor:

#### **Elbow Angle** (Primary)
| Phase | Angle Range | Description |
|-------|-------------|-------------|
| **Starting Position (DOWN)** | 170-180° | Arm almost fully extended, slight bend to protect elbow |
| **Contracted Position (UP)** | 30-50° | Fully contracted bicep, forearm close to upper arm |
| **Mid-Range** | 90-120° | Transition phase |

**Validation Rules:**
- ✅ **Good rep:** Start at >165°, curl to <55°, return to >165°
- ⚠️ **Partial rep:** Doesn't reach <55° or doesn't extend to >165°
- ❌ **Poor form:** Swinging, using momentum

#### **Shoulder Angle** (Secondary - for form check)
| Position | Angle Range | Description |
|----------|-------------|-------------|
| **Proper Form** | 5-30° | Shoulder stays relatively fixed, minimal movement |
| **Compensating** | >40° | Shoulder swinging forward = using momentum |
| **Hyperextension** | <5° with backward movement | Leaning back = cheating |

**Additional Checks:**
- Elbow position should stay relatively fixed (not swinging forward/backward)
- Torso should remain upright (minimal lean)

---

## 🏋️ **2. SQUAT (Bodyweight/Barbell)**

### Joint Angles to Monitor:

#### **Knee Angle** (Primary)
| Phase | Angle Range | Description |
|-------|-------------|-------------|
| **Standing Position** | 170-180° | Legs almost fully extended |
| **Parallel Squat** | 85-100° | Thighs parallel to ground (recommended depth) |
| **Deep Squat** | 60-85° | Below parallel (advanced) |
| **ATG (Ass-To-Grass)** | 30-60° | Very deep squat (requires mobility) |

**Validation Rules:**
- ✅ **Good rep (Parallel):** Start at >165°, squat to 85-100°, return to >165°
- ✅ **Good rep (Deep):** Start at >165°, squat to 60-85°, return to >165°
- ⚠️ **Partial rep:** Doesn't reach <100° (not deep enough)
- ❌ **Too deep:** <55° (if lacking mobility, risk of injury)

#### **Hip Angle** (Secondary)
| Position | Angle Range | Description |
|----------|-------------|-------------|
| **Standing** | 165-180° | Hip extended |
| **Parallel Squat** | 70-90° | Hip flexed properly |
| **Deep Squat** | 40-70° | Hip deeply flexed |

**Additional Checks:**
- Knees should track over toes (not caving inward)
- Back should stay neutral (not excessively rounded)
- Weight should be on heels, not toes

---

## 🏋️ **3. SHOULDER PRESS (Overhead Press)**

### Joint Angles to Monitor:

#### **Elbow Angle** (Primary)
| Phase | Angle Range | Description |
|-------|-------------|-------------|
| **Starting Position (DOWN)** | 80-95° | Elbows at 90°, weights at shoulder level |
| **Pressed Position (UP)** | 165-180° | Arms fully extended overhead |
| **Mid-Range** | 120-150° | Transition |

**Validation Rules:**
- ✅ **Good rep:** Start at 80-95°, press to >160°, return to 80-95°
- ⚠️ **Partial rep:** Doesn't fully extend to >160°
- ❌ **Poor form:** Hyperextension or locking out too hard

#### **Shoulder Angle** (Shoulder-to-Torso)
| Position | Angle Range | Description |
|----------|-------------|-------------|
| **Starting** | 85-100° | Arms at shoulder level |
| **Top** | 165-180° | Arms vertical, aligned with ears |

**Additional Checks:**
- Core should be engaged (minimal arch in lower back)
- Head should stay neutral (not jutting forward)
- No excessive lean backward

---

## 🏃 **4. PUSH-UP**

### Joint Angles to Monitor:

#### **Elbow Angle**
| Phase | Angle Range | Description |
|-------|-------------|-------------|
| **Top Position** | 170-180° | Arms extended |
| **Bottom Position** | 70-90° | Chest near ground, elbows at ~90° |

#### **Hip/Body Alignment**
| Position | Angle Range | Description |
|----------|-------------|-------------|
| **Proper Plank** | 165-180° | Body forms straight line |
| **Sagging Hips** | >180° | Hips dropping (poor form) |
| **Pike Position** | <165° | Hips too high |

---

## 🧘 **5. PLANK (Static Hold)**

### Joint Angles to Monitor:

#### **Hip Angle** (Body Alignment)
| Position | Angle Range | Description |
|-------|-------------|-------------|
| **Proper Form** | 170-180° | Body in straight line from head to heels |
| **Sagging** | >185° | Hips dropping (weak core) |
| **Pike** | <165° | Hips too high (not engaging properly) |

#### **Shoulder Angle**
| Position | Angle Range | Description |
|----------|-------------|-------------|
| **Proper** | 85-100° | Shoulders directly over elbows/hands |

---

## 🦵 **6. LUNGE (Forward/Reverse)**

### Joint Angles to Monitor:

#### **Front Knee Angle**
| Phase | Angle Range | Description |
|-------|-------------|-------------|
| **Starting** | 170-180° | Standing position |
| **Bottom of Lunge** | 85-95° | Front knee at ~90° |

#### **Back Knee Angle**
| Phase | Angle Range | Description |
|-------|-------------|-------------|
| **Bottom** | 85-95° | Back knee near ground, also at ~90° |

---

## 🎯 **UPDATED VALIDATION LOGIC**

### **Bicep Curl - Revised Thresholds:**

```python
# Starting position (arm extended)
DOWN_POSITION = elbow_angle > 165°

# Fully contracted position
UP_POSITION = elbow_angle < 55°

# Shoulder stability check (FIXED)
PROPER_SHOULDER_FORM = 5° < shoulder_angle < 35°

# Rep counting logic
def count_rep(current_angle, previous_stage):
    if current_angle > 165 and previous_stage == "up":
        increment_rep()
        return "down"
    elif current_angle < 55:
        return "up"
    return previous_stage
```

### **Squat - Revised Thresholds:**

```python
# Standing position
STANDING = knee_angle > 165°

# Parallel squat (recommended minimum depth)
PARALLEL_SQUAT = 85° < knee_angle < 100°

# Deep squat
DEEP_SQUAT = 60° < knee_angle < 85°

# Too deep (risk for some people)
TOO_DEEP = knee_angle < 60°

# Rep counting logic
def count_rep(current_angle, previous_stage):
    if current_angle > 165 and previous_stage == "squat":
        increment_rep()
        return "standing"
    elif current_angle < 100:  # Reached parallel or below
        return "squat"
    return previous_stage
```

---

## 🔧 **Implementation Tips**

### **1. Add Tolerance Ranges**
Real-world measurements have noise, so add ±5° tolerance:
```python
def is_in_range(angle, target, tolerance=5):
    return target - tolerance <= angle <= target + tolerance
```

### **2. Add Smoothing/Filtering**
Use a moving average to reduce jitter:
```python
angle_history = []
smoothed_angle = np.mean(angle_history[-5:])  # Average of last 5 frames
```

### **3. Add Transition States**
Don't instantly switch states:
```python
# Require 3 consecutive frames in new state before switching
if angle_in_new_state_for_3_frames:
    change_state()
```

### **4. Per-Exercise Calibration**
Let users calibrate their range for their body:
```python
"Stand in starting position... (measuring baseline)"
user_starting_angle = current_angle
adjusted_thresholds = baseline_threshold + (user_starting_angle - ideal_angle)
```

---

## 📊 **Common Form Issues and Detection**

### **Bicep Curl:**
- **Issue:** Swinging shoulders = Shoulder angle changes by >20° during curl
- **Issue:** Using back = Torso lean >15°
- **Issue:** Partial reps = Not reaching full ROM (<55° or >165°)

### **Squat:**
- **Issue:** Knees caving = Knee tracking angle (needs horizontal landmark tracking)
- **Issue:** Heels lifting = Ankle angle check
- **Issue:** Forward lean = Hip-to-shoulder angle

---

## 🎓 **References**

- NASM Essentials of Personal Fitness Training
- ACE Personal Trainer Manual
- Starting Strength by Mark Rippetoe
- Biomechanics of Sport and Exercise (Peter McGinnis)

---

**Next:** Implement these updated thresholds in the code!
