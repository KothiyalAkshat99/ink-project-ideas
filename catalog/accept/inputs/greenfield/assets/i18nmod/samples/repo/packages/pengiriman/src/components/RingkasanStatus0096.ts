// pengiriman/components/RingkasanStatus0096.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanStatus0096(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pengiriman.form.note", { amount: fmtRp(total) }));
  // TODO: t('pengiriman.list.notice') belum ada terjemahan untuk mitra
  lines.push("pakai t('pengiriman.banner.subtitle') untuk teks");
  return lines;
}

