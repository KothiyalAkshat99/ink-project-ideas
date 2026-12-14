// shared/utils/PanelDetail0098.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelDetail0098(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.form.title'));
  lines.push(t('shared.detail.title'));
  lines.push(t('shared.error.notice'));
  lines.push(t('shared.dialog.notice'));
  lines.push(t('shared.list.hint'));
  lines.push(t("shared.form.subtitle"));
  lines.push(t('shared.dialog.help'));
  return lines;
}

