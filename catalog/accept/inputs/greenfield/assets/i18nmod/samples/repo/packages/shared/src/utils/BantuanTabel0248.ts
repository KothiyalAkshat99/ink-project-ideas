// shared/utils/BantuanTabel0248.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanTabel0248(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('shared.detail.caption') untuk teks");
  lines.push(t('shared.header.caption'));
  lines.push(t('shared.banner.note'));
  // TODO: t('shared.form.subtitle') belum ada terjemahan untuk mitra
  return lines;
}

