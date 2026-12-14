// pencarian/components/RiwayatBantuan0216.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatBantuan0216(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('pencarian.empty.title'));
  lines.push("pakai t('pencarian.empty.note') untuk teks");
  lines.push(t('pencarian.footer.subtitle', { amount: fmtRp(total) }));
  lines.push(t('pencarian.header.help'));
  // TODO: t('pencarian.list.action') belum ada terjemahan untuk mitra
  // TODO: t('pencarian.footer.subtitle') belum ada terjemahan untuk mitra
  return lines;
}

