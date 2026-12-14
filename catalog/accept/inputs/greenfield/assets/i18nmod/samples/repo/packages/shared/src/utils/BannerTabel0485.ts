// shared/utils/BannerTabel0485.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerTabel0485(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.list.cta'));
  lines.push(t('shared.error.help'));
  lines.push("pakai t('shared.header.action') untuk teks");
  // TODO: t('shared.list.subtitle') belum ada terjemahan untuk mitra
  return lines;
}

