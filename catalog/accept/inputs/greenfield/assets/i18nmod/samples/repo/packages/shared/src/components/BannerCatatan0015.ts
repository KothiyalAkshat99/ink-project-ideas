// shared/components/BannerCatatan0015.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerCatatan0015(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("shared.list.hint"));
  lines.push(t ('shared.form.title'));
  lines.push(t('shared.form.note'));
  lines.push("pakai t('shared.form.title') untuk teks");
  return lines;
}

