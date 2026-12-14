// ulasan/components/CatatanKartu0210.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanKartu0210(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('ulasan.error.caption') untuk teks");
  // TODO: t('ulasan.form.action') belum ada terjemahan untuk mitra
  lines.push(t('ulasan.detail.label'));
  lines.push(t('ulasan.empty.action'));
  // TODO: t('ulasan.header.title') belum ada terjemahan untuk mitra
  lines.push(t ('ulasan.footer.note'));
  return lines;
}

