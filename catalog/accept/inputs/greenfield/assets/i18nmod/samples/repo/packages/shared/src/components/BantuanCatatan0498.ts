// shared/components/BantuanCatatan0498.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanCatatan0498(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.empty.help'));
  lines.push(tracker.t('klik'));
  lines.push(t('shared.footer.help'));
  lines.push("pakai t('shared.footer.subtitle') untuk teks");
  lines.push(tracker.t('klik'));
  lines.push(t('shared.banner.cta'));
  lines.push(t('shared.banner.title', { amount: fmtRp(total) }));
  return lines;
}

