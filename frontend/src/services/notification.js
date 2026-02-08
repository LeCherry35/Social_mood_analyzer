import { notification } from 'antd';

const notificationConfig = {
  top: 24,
  duration: 4.5,
};

export const showSuccess = (message, description = null) => {
  notification.success({
    ...notificationConfig,
    message,
    description,
  });
};

export const showError = (message, description = null) => {
  notification.error({
    ...notificationConfig,
    message,
    description,
  });
};

export const showWarning = (message, description = null) => {
  notification.warning({
    ...notificationConfig,
    message,
    description,
  });
};

export const showInfo = (message, description = null) => {
  notification.info({
    ...notificationConfig,
    message,
    description,
  });
};

export default {
  showSuccess,
  showError,
  showWarning,
  showInfo,
};
