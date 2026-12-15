// shared/pages/PanelDaftar0463.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelDaftar0463(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.banner.cta'));
  lines.push(t("shared.detail.label", { amount: fmtRp(total) }));
  lines.push(t('shared.banner.note'));
  lines.push(t('shared.detail.cta'));
  return lines;
}

