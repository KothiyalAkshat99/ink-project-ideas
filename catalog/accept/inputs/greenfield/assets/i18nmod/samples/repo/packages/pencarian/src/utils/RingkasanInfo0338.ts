// pencarian/utils/RingkasanInfo0338.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanInfo0338(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pencarian.list.title", { amount: fmtRp(total) }));
  lines.push("pakai t('pencarian.dialog.action') untuk teks");
  lines.push(t('pencarian.header.caption'));
  lines.push(t('pencarian.list.notice'));
  return lines;
}

