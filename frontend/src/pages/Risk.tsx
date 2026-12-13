import { useState } from 'react'
import { api, storage, type RiskAssessment } from '../api'
import { AlertIcon, CheckIcon, FlaskIcon, HomeIcon } from '../components/icons'
import { Badge, Button, Card, CardHeader, Field, SelectField, Spinner, ToggleField } from '../components/ui'
import { replacePcosWithPmos } from '../text'

type SelectOption = { value: string; label: string }

type FormField = {
  key: string
  label: string
  min?: number
  max?: number
  step?: number
  unit?: string
  hint?: string
  type?: 'number' | 'select'
  options?: SelectOption[]
}

type ModelType = 'clinical' | 'home'

const BLOOD_GROUP_OPTIONS: SelectOption[] = [
  { value: 'A+', label: 'A+' },
  { value: 'A-', label: 'A-' },
  { value: 'B+', label: 'B+' },
  { value: 'B-', label: 'B-' },
  { value: 'O+', label: 'O+' },
  { value: 'O-', label: 'O-' },
  { value: 'AB+', label: 'AB+' },
  { value: 'AB-', label: 'AB-' },
]

const CYCLE_RI_OPTIONS: SelectOption[] = [
  { value: 'Regular', label: 'Regular (21–35 days)' },
  { value: 'Irregular', label: 'Irregular (variable)' },
  { value: 'Unknown', label: 'Unknown / not sure' },
]

const HOME_BLOOD_GROUP_OPTIONS: SelectOption[] = [
  { value: 'A+', label: 'A+' },
  { value: 'A-', label: 'A-' },
  { value: 'B+', label: 'B+' },
  { value: 'B-', label: 'B-' },
  { value: 'O+', label: 'O+' },
  { value: 'O-', label: 'O-' },
  { value: 'AB+', label: 'AB+' },
  { value: 'AB-', label: 'AB-' },
]

const HOME_PERIOD_FREQ_OPTIONS: SelectOption[] = [
  { value: '1', label: 'Every month (regular)' },
  { value: '2', label: 'Every 2 months' },
  { value: '3', label: 'Every 3 months' },
  { value: '4', label: 'Every 4 months' },
  { value: '5', label: 'Every 5 months' },
  { value: '6', label: 'Every 6 months or less' },
]

const YES_NO_OPTIONS: SelectOption[] = [
  { value: '1', label: 'Yes' },
  { value: '0', label: 'No' },
]

// Clinical model fields
const CLINICAL_GROUPS: { title: string; description: string; fields: FormField[] }[] = [
  {
    title: 'About you',
    description: 'Basic vitals and history',
    fields: [
      { key: 'age', label: 'Age', min: 10, max: 60, unit: 'yrs' },
      { key: 'blood_group', label: 'Blood group', type: 'select', options: BLOOD_GROUP_OPTIONS, hint: 'Select your blood type' },
      { key: 'pulse_rate', label: 'Pulse rate', min: 40, max: 150, unit: 'bpm' },
      { key: 'hb', label: 'Haemoglobin', min: 5, max: 20, step: 0.1, unit: 'g/dl' },
      { key: 'marriage_status', label: 'Marriage status', min: 0, max: 40, unit: 'yrs' },
    ],
  },
  {
    title: 'Menstrual cycle',
    description: 'Cycle pattern over recent months',
    fields: [
      { key: 'cycle_ri', label: 'Cycle regularity', type: 'select', options: CYCLE_RI_OPTIONS, hint: 'Regular = consistent 21–35 days, Irregular = variable length, Unknown = not sure' },
      { key: 'cycle_length', label: 'Cycle length', min: 1, max: 120, unit: 'days' },
    ],
  },
  {
    title: 'Hormones & blood work',
    description: 'Values from your latest lab report',
    fields: [
      { key: 'i_beta_hcg', label: 'I beta-HCG', min: 0, max: 1000, step: 0.01, unit: 'mIU/mL' },
      { key: 'ii_beta_hcg', label: 'II beta-HCG', min: 0, max: 1000, step: 0.01, unit: 'mIU/mL' },
      { key: 'fsh', label: 'FSH', min: 0, max: 50, step: 0.01, unit: 'mIU/mL' },
      { key: 'tsh', label: 'TSH', min: 0, max: 50, step: 0.01, unit: 'mIU/L' },
      { key: 'prl', label: 'Prolactin (PRL)', min: 0, max: 150, step: 0.01, unit: 'ng/mL' },
      { key: 'vit_d3', label: 'Vitamin D3', min: 0, max: 100, step: 0.1, unit: 'ng/mL' },
      { key: 'prg', label: 'Progesterone (PRG)', min: 0, max: 60, step: 0.01, unit: 'ng/mL' },
      { key: 'rbs', label: 'Random blood sugar', min: 30, max: 400, unit: 'mg/dl' },
    ],
  },
  {
    title: 'Body measurements',
    description: 'From your measurements or scan',
    fields: [
      { key: 'waist_hip_ratio', label: 'Waist : hip ratio', min: 0.5, max: 1.5, step: 0.01 },
    ],
  },
  {
    title: 'Ultrasound',
    description: 'Follicle counts per ovary',
    fields: [
      { key: 'follicle_no_l', label: 'Follicle count (left)', min: 0, max: 50 },
      { key: 'follicle_no_r', label: 'Follicle count (right)', min: 0, max: 50 },
    ],
  },
]

const CLINICAL_BINARY: { key: string; label: string }[] = [
  { key: 'weight_gain', label: 'Unexplained weight gain' },
  { key: 'hair_growth', label: 'Excess hair growth (hirsutism)' },
  { key: 'skin_darkening', label: 'Skin darkening' },
  { key: 'hair_loss', label: 'Hair loss / thinning' },
  { key: 'reg_exercise', label: 'Regular exercise' },
]

// Home-based model fields
const HOME_GROUPS: { title: string; description: string; fields: FormField[] }[] = [
  {
    title: 'Basic info',
    description: 'Your age, height, weight, and blood group',
    fields: [
      { key: 'age', label: 'Age', min: 10, max: 60, unit: 'yrs' },
      { key: 'weight_kg', label: 'Weight', min: 30, max: 150, unit: 'kg' },
      { key: 'height_cm', label: 'Height', min: 120, max: 200, unit: 'cm' },
      { key: 'blood_group', label: 'Blood group', type: 'select', options: HOME_BLOOD_GROUP_OPTIONS, hint: 'Select your blood type' },
    ],
  },
  {
    title: 'Menstrual cycle',
    description: 'Your period pattern',
    fields: [
      { key: 'period_freq_months', label: 'Period frequency', type: 'select', options: HOME_PERIOD_FREQ_OPTIONS, hint: 'How often do you get periods? 1 = every month (regular)' },
      { key: 'periods_regular', label: 'Are periods regular?', type: 'select', options: YES_NO_OPTIONS, hint: 'Yes = regular cycle length, No = irregular' },
      { key: 'period_length_days', label: 'Period length', min: 1, max: 30, unit: 'days', hint: 'How many days does your period last?' },
    ],
  },
  {
    title: 'Symptoms',
    description: 'Select all that apply to you',
    fields: [
      { key: 'weight_gain', label: 'Recent weight gain', type: 'select', options: YES_NO_OPTIONS },
      { key: 'hair_growth', label: 'Excess facial/body hair', type: 'select', options: YES_NO_OPTIONS },
      { key: 'skin_darkening', label: 'Skin darkening (neck, underarms)', type: 'select', options: YES_NO_OPTIONS },
      { key: 'hair_loss', label: 'Hair loss / thinning', type: 'select', options: YES_NO_OPTIONS },
      { key: 'acne', label: 'Acne (face, jawline)', type: 'select', options: YES_NO_OPTIONS },
      { key: 'mood_swings', label: 'Mood swings', type: 'select', options: YES_NO_OPTIONS },
    ],
  },
  {
    title: 'Lifestyle',
    description: 'Your daily habits',
    fields: [
      { key: 'fast_food', label: 'Eat fast food regularly', type: 'select', options: YES_NO_OPTIONS },
      { key: 'exercise', label: 'Exercise regularly', type: 'select', options: YES_NO_OPTIONS },
    ],
  },
]

const CLINICAL_DEFAULTS: Record<string, number | string> = {
  age: 26,
  blood_group: 'A+',
  pulse_rate: 72,
  hb: 12.5,
  marriage_status: 0,
  cycle_ri: 'Regular',
  cycle_length: 30,
  i_beta_hcg: 2,
  ii_beta_hcg: 180,
  fsh: 5.7,
  tsh: 2,
  prl: 22,
  vit_d3: 20,
  prg: 0.5,
  rbs: 100,
  waist_hip_ratio: 0.88,
  follicle_no_l: 8,
  follicle_no_r: 8,
  weight_gain: 0,
  hair_growth: 0,
  skin_darkening: 0,
  hair_loss: 0,
  reg_exercise: 0,
}

const HOME_DEFAULTS: Record<string, number | string> = {
  age: 26,
  weight_kg: 65,
  height_cm: 165,
  blood_group: 'A+',
  period_freq_months: '1',
  weight_gain: '0',
  hair_growth: '0',
  skin_darkening: '0',
  hair_loss: '0',
  acne: '0',
  fast_food: '0',
  exercise: '1',
  mood_swings: '0',
  periods_regular: '1',
  period_length_days: 5,
}

export default function Risk() {
  const [modelType, setModelType] = useState<ModelType>('clinical')
  const [values, setValues] = useState<Record<string, number | string>>({ ...CLINICAL_DEFAULTS })
  const [result, setResult] = useState<RiskAssessment | null>(storage.getLastAssessment())
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const defaults = modelType === 'clinical' ? CLINICAL_DEFAULTS : HOME_DEFAULTS
  const binaryFields = modelType === 'clinical' ? CLINICAL_BINARY : []

  // Reset values when model type changes
  const handleModelChange = (newType: ModelType) => {
    setModelType(newType)
    setValues({ ...(newType === 'clinical' ? CLINICAL_DEFAULTS : HOME_DEFAULTS) })
    setResult(null)
    setError(null)
  }

  const set = (key: string, v: number | string) => setValues((prev) => ({ ...prev, [key]: v }))

  const submit = async () => {
    setError(null)
    const isClinical = modelType === 'clinical'
    
    if (isClinical) {
      const numericKeys = CLINICAL_GROUPS.flatMap(g => g.fields.filter(f => f.type !== 'select').map(f => f.key))
      numericKeys.push(...CLINICAL_BINARY.map(f => f.key))
      const missing = numericKeys.filter(key => !Number.isFinite(values[key]))
      if (missing.length > 0) {
        setError('Please fill in every field before running the assessment.')
        return
      }
    } else {
      // Home model - all fields are select or number, validate all
      const allKeys = HOME_GROUPS.flatMap(g => g.fields.map(f => f.key))
      const missing = allKeys.filter(key => values[key] === '' || values[key] === undefined || values[key] === null)
      if (missing.length > 0) {
        setError('Please fill in every field before running the assessment.')
        return
      }
    }

    setLoading(true)
    try {
      let res
      if (isClinical) {
        res = await api.predict(values)
      } else {
        res = await api.predictHome(values)
      }
      setResult(storage.setLastAssessment(res))
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Assessment failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const tone =
    result?.risk_level === 'high' ? 'bad' : result?.risk_level === 'moderate' ? 'warn' : 'good'

  return (
    <div className="page">
      <div className="model-selector">
        <label className={`model-tab${modelType === 'clinical' ? ' active' : ''}`} onClick={() => handleModelChange('clinical')}>
          <FlaskIcon size={18} />
          <span>Clinical Parameters</span>
          <span className="model-desc">Lab values, ultrasound, blood work</span>
        </label>
        <label className={`model-tab${modelType === 'home' ? ' active' : ''}`} onClick={() => handleModelChange('home')}>
          <HomeIcon size={18} />
          <span>Home Symptoms</span>
          <span className="model-desc">Questionnaire-based, no lab tests needed</span>
        </label>
      </div>

      {result && (
        <Card className="result-card">
          <CardHeader
            title="Your result"
            subtitle={
              result.assessed_at
                ? new Date(result.assessed_at).toLocaleString()
                : 'Previous assessment'
            }
            action={<Badge tone={tone}>{result.risk_level} risk</Badge>}
          />
          {modelType === 'clinical' && (
            <p className="big-number">
              {(result.probability_pcos * 100).toFixed(0)}
              <span className="big-unit">% likelihood of PMOS</span>
            </p>
          )}
          <p className="result-diagnosis">{replacePcosWithPmos(result.diagnosis)}</p>
          <p className="model-badge">Model: {result.model_type}</p>
          <ul className="recommendations">
            {result.recommendations.map((rec) => (
              <li key={rec}>
                <CheckIcon size={15} />
                <span>{replacePcosWithPmos(rec)}</span>
              </li>
            ))}
          </ul>
        </Card>
      )}

      {error && (
        <div className="alert alert-error" role="alert">
          <AlertIcon size={17} />
          <span>{error}</span>
        </div>
      )}

      <form
        className="form-stack"
        onSubmit={(e) => {
          e.preventDefault()
          void submit()
        }}
      >
        {(modelType === 'clinical' ? CLINICAL_GROUPS : HOME_GROUPS).map((group) => (
          <Card key={group.title}>
            <CardHeader title={group.title} subtitle={group.description} />
            <div className="field-grid">
              {group.fields.map((f) => {
                if (f.type === 'select') {
                  return (
                    <SelectField
                      key={f.key}
                      label={f.label}
                      hint={f.hint}
                      value={values[f.key] as string}
                      options={f.options!}
                      onChange={(v) => set(f.key, v)}
                    />
                  )
                }
                return (
                  <Field
                    key={f.key}
                    label={f.label}
                    unit={f.unit}
                    hint={f.hint}
                    min={f.min ?? 0}
                    max={f.max ?? 1000}
                    step={f.step ?? 1}
                    value={values[f.key] as number}
                    onChange={(v) => set(f.key, v)}
                  />
                )
              })}
            </div>
          </Card>
        ))}

        {modelType === 'clinical' && binaryFields.length > 0 && (
          <Card>
            <CardHeader title="Symptoms" subtitle="Select what applies to you today" />
            <div className="field-grid">
              {binaryFields.map((f) => (
                <ToggleField
                  key={f.key}
                  label={f.label}
                  value={values[f.key] as number}
                  onChange={(v) => set(f.key, v)}
                />
              ))}
            </div>
          </Card>
        )}

        <div className="form-actions">
          <Button type="submit" variant="primary" disabled={loading} fullWidth>
            {loading ? 'Analysing…' : 'Run assessment'}
          </Button>
          <Button
            variant="ghost"
            onClick={() => setValues({ ...defaults })}
            disabled={loading}
            fullWidth
          >
            Reset to defaults
          </Button>
        </div>
        {loading && <Spinner label="Running the model on your inputs…" />}
      </form>

      <p className="disclaimer">
        The score is produced by {modelType === 'clinical' ? 'an MLP ensemble' : 'a Gradient Boosting model'} trained on {modelType === 'clinical' ? 'clinical PMOS data' : 'home-based questionnaire data'} and is
        for screening support only.
      </p>
    </div>
  )
}