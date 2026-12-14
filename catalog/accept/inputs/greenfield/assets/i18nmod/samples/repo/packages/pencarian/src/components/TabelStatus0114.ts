// pencarian/components/TabelStatus0114.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelStatus0114(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pencarian.form.note"));
  // TODO: t('pencarian.empty.notice') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.detail.subtitle', { amount: fmtRp(total) }));
  lines.push(t('pencarian.empty.hint'));
  return lines;
}

