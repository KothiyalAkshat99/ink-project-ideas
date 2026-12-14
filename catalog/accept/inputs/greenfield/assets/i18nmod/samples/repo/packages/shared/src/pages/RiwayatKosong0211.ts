// shared/pages/RiwayatKosong0211.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatKosong0211(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.detail.notice', { amount: fmtRp(total) }));
  lines.push("pakai t('shared.empty.action') untuk teks");
  lines.push(t("shared.detail.action"));
  // TODO: t('shared.list.cta') belum ada terjemahan untuk mitra
  // TODO: t('shared.header.help') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  return lines;
}

