// pencarian/components/MenuKosong0366.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuKosong0366(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pencarian.dialog.title", { amount: fmtRp(total) }));
  // TODO: t('pencarian.header.title') belum ada terjemahan untuk mitra
  return lines;
}

