// shared/utils/StatusFilter0350.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusFilter0350(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.banner.label'));
  lines.push(t('shared.error.hint', { amount: fmtRp(total) }));
  lines.push(t('shared.error.cta'));
  lines.push(t('shared.dialog.title'));
  lines.push(t ("shared.error.help"));
  lines.push("pakai t('shared.detail.notice') untuk teks");
  lines.push(t("shared.list.action"));
  return lines;
}

