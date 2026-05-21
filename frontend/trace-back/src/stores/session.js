import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

/**
 * 会话状态管理 Store
 * 说明：后端已使用 langraph 实现会话状态管理，此 Store 主要用于：
 * 1. 缓存后端返回的状态
 * 2. UI层状态同步
 * 3. 快速判断当前状态（避免频繁调用后端）
 */
export const useSessionStore = defineStore('session', () => {
  // ============ 会话基本信息 ============
  // 当前会话ID
  const currentSessionId = ref(null)
  // 当前会话标题
  const currentSessionTitle = ref('新对话')
  // 当前会话状态（后端返回）
  const sessionStatus = ref('ACTIVE') // ACTIVE, ENDED, PAUSED

  // ============ 模式状态（前后端同步）===========
  // 当前模式：'normal'（普通问答）| 'guide'（引导模式）
  const currentMode = ref('guide')
  // 后端流程状态（来自 langraph state）
  const flowStatus = ref('idle') // idle, chatting, guiding, summarizing, finished, interrupted
  // 是否有进行中的流程
  const hasActiveFlow = computed(() => {
    return flowStatus.value === 'chatting' || flowStatus.value === 'guiding'
  })
  // 是否可以切换模式（会话结束时）
  const canSwitchMode = computed(() => {
    return flowStatus.value === 'finished' || flowStatus.value === 'interrupted' || flowStatus.value === 'idle'
  })

  // ============ 引导模式特有状态（后端返回）===========
  const guideState = ref({
    originWrongText: '',      // 错题原文
    knowledgePoints: [],      // 知识点列表
    needConfirmSave: false,   // 是否需要确认保存
    currentStep: 0,          // 当前步骤
    totalSteps: 0            // 总步骤数
  })

  // ============ UI状态（前端独有）===========
  // 是否显示确认保存弹窗
  const showConfirmModal = ref(false)
  // 是否正在加载
  const isLoading = ref(false)

  // ============ 方法 ============

  /**
   * 设置当前会话
   * @param {string} sessionId - 会话ID
   * @param {string} title - 会话标题
   * @param {string} status - 会话状态
   */
  const setCurrentSession = (sessionId, title = '新对话', status = 'ACTIVE') => {
    currentSessionId.value = sessionId
    currentSessionTitle.value = title
    sessionStatus.value = status
  }

  /**
   * 更新后端状态（从 langraph 返回同步）
   * @param {Object} state - 后端返回的状态对象
   */
  const updateBackendState = (state) => {
    if (state.mode !== undefined) {
      currentMode.value = state.mode
    }
    if (state.flowStatus !== undefined) {
      flowStatus.value = state.flowStatus
    }
    if (state.guideState !== undefined) {
      guideState.value = { ...guideState.value, ...state.guideState }
    }
    if (state.sessionStatus !== undefined) {
      sessionStatus.value = state.sessionStatus
    }
  }

  /**
   * 开始新的会话流程
   * @param {string} sessionId - 会话ID
   * @param {string} mode - 模式
   */
  const startFlow = (sessionId, mode = 'normal') => {
    currentSessionId.value = sessionId
    currentMode.value = mode
    flowStatus.value = mode === 'guide' ? 'guiding' : 'chatting'
    guideState.value.needConfirmSave = false
  }

  /**
   * 完成当前流程（后端通知）
   */
  const completeFlow = () => {
    flowStatus.value = 'finished'
  }

  /**
   * 中断当前流程
   */
  const interruptFlow = () => {
    flowStatus.value = 'interrupted'
    guideState.value.needConfirmSave = false
  }

  /**
   * 设置需要确认保存
   * @param {boolean} needConfirm - 是否需要确认
   * @param {string} wrongText - 错题原文
   * @param {Array} knowledgePoints - 知识点列表
   */
  const setNeedConfirmSave = (needConfirm, wrongText = '', knowledgePoints = []) => {
    guideState.value.needConfirmSave = needConfirm
    guideState.value.originWrongText = wrongText
    guideState.value.knowledgePoints = knowledgePoints
    if (needConfirm) {
      flowStatus.value = 'summarizing'
    }
  }

  /**
   * 确认保存（发送给后端后调用）
   */
  const confirmSave = () => {
    guideState.value.needConfirmSave = false
    flowStatus.value = 'finished'
    sessionStatus.value = 'ENDED'
  }

  /**
   * 取消保存
   */
  const cancelSave = () => {
    guideState.value.needConfirmSave = false
    flowStatus.value = 'interrupted'
  }

  /**
   * 重置会话状态（新建会话时）
   */
  const resetSession = () => {
    currentSessionId.value = null
    currentSessionTitle.value = '新对话'
    sessionStatus.value = 'ACTIVE'
    currentMode.value = 'guide'
    flowStatus.value = 'idle'
    guideState.value = {
      originWrongText: '',
      knowledgePoints: [],
      needConfirmSave: false,
      currentStep: 0,
      totalSteps: 0
    }
    showConfirmModal.value = false
  }

  /**
   * 切换模式（仅在会话结束后）
   */
  const switchMode = () => {
    if (canSwitchMode.value) {
      currentMode.value = currentMode.value === 'guide' ? 'normal' : 'guide'
      flowStatus.value = 'idle'
    }
  }

  return {
    // 状态
    currentSessionId,
    currentSessionTitle,
    sessionStatus,
    currentMode,
    flowStatus,
    guideState,
    showConfirmModal,
    isLoading,
    
    // 计算属性
    hasActiveFlow,
    canSwitchMode,
    
    // 方法
    setCurrentSession,
    updateBackendState,
    startFlow,
    completeFlow,
    interruptFlow,
    setNeedConfirmSave,
    confirmSave,
    cancelSave,
    resetSession,
    switchMode
  }
})
