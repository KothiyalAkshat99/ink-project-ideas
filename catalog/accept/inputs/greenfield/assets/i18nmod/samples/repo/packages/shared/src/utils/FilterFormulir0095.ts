// shared/utils/FilterFormulir0095.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterFormulir0095(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('shared.error.note') untuk teks");
  lines.push(t("shared.summary.cta"));
  lines.push(t('shared.banner.hint'));
  lines.push(t('shared.dialog.hint'));
  lines.push(tracker.t('klik'));
  lines.push(t('shared.detail.caption'));
  return lines;
}

